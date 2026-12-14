"""Transport contracts: one request, explicit failures, and no secret-bearing logs."""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from mnemo_luna.config import Config, ModelConfig
from mnemo_luna.transport import APIError, ChatClient, resolve_api_key


def completed(**changes):
    result = {
        "id": "generation-test",
        "model": "openai/gpt-6-luna",
        "provider": "OpenAI",
        "choices": [{"finish_reason": "stop", "message": {"content": "  answer  "}}],
        "usage": {"prompt_tokens": 12, "completion_tokens": 1, "total_tokens": 13},
    }
    result.update(changes)
    return result


class ChatTransportTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {"OPENROUTER_API_KEY": "unit-test-key"}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.cfg = ModelConfig(trust_env=False)
        self.messages = [{"role": "user", "content": "PRIVATE-TRANSCRIPT-SENTINEL"}]

    def client_returning(self, payload=None, *, status=200, text=None):
        requests = []

        def handle(request):
            requests.append(request)
            if text is not None:
                return httpx.Response(status, text=text)
            return httpx.Response(status, json=payload)

        return ChatClient(transport=httpx.MockTransport(handle)), requests

    def test_one_json_request_with_provider_fallbacks_disabled(self):
        client, requests = self.client_returning(completed())
        answer = client.complete(self.cfg, self.messages, stage="extract", json_mode=True)
        self.assertEqual(answer.text, "answer")
        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(str(request.url), "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(request.headers["Authorization"], "Bearer unit-test-key")
        body = json.loads(request.content)
        self.assertEqual(body["model"], "openai/gpt-6-luna")
        self.assertEqual(body["response_format"], {"type": "json_object"})
        self.assertEqual(body["provider"], {"allow_fallbacks": False, "require_parameters": True})
        self.assertFalse(body["stream"])
        for key in ("models", "route", "plugins", "temperature", "max_tokens"):
            self.assertNotIn(key, body)
        receipt = answer.receipt
        self.assertEqual(receipt["http_requests"], 1)
        self.assertEqual(receipt["status"], "ok")
        self.assertEqual(receipt["generation_id"], "generation-test")
        self.assertEqual(receipt["requested_model"], receipt["returned_model"])
        self.assertEqual(len(receipt["request_sha256"]), 64)
        self.assertNotIn("PRIVATE-TRANSCRIPT-SENTINEL", json.dumps(receipt))
        self.assertNotIn("unit-test-key", json.dumps(receipt))

    def test_configuration_options_are_sent_explicitly(self):
        client, requests = self.client_returning(completed())
        cfg = ModelConfig(temperature=0.0, request_options={
            "reasoning": {"effort": "low"}, "seed": 17,
            "provider": {"only": ["openai"]},
        })
        client.complete(cfg, self.messages, stage="answer")
        body = json.loads(requests[0].content)
        self.assertEqual(body["temperature"], 0.0)
        self.assertEqual(body["reasoning"], {"effort": "low"})
        self.assertEqual(body["seed"], 17)
        self.assertEqual(body["provider"]["only"], ["openai"])
        self.assertNotIn("response_format", body)

    def test_http_errors_do_not_retry_or_expose_server_body(self):
        for status in (301, 400, 401, 429, 500, 503):
            with self.subTest(status=status):
                client, requests = self.client_returning(status=status, text="SECRET-ERROR-BODY")
                with self.assertRaises(APIError) as failure:
                    client.complete(self.cfg, self.messages, stage="extract", json_mode=True)
                self.assertEqual(len(requests), 1)
                self.assertEqual(client.receipts[0]["status"], "failed")
                self.assertNotIn("SECRET-ERROR-BODY", str(failure.exception))
                self.assertNotIn("SECRET-ERROR-BODY", json.dumps(client.receipts))

    def test_http_200_error_payloads_do_not_retry(self):
        payloads = [
            {"error": {"message": "SECRET-ERROR-BODY", "code": 502}},
            completed(choices=[{"finish_reason": "stop", "error": {"message": "SECRET-ERROR-BODY"},
                                "message": {"content": "a partial answer"}}]),
            completed(choices=[]),
            completed(choices=[{"finish_reason": "stop", "message": {"content": "first"}},
                               {"finish_reason": "stop", "message": {"content": "second"}}]),
            completed(choices="invalid"),
            [],
        ]
        for payload in payloads:
            with self.subTest(payload_type=type(payload).__name__):
                client, requests = self.client_returning(payload)
                with self.assertRaises(APIError) as failure:
                    client.complete(self.cfg, self.messages, stage="answer")
                self.assertEqual(len(requests), 1)
                self.assertNotIn("SECRET-ERROR-BODY", str(failure.exception))

    def test_invalid_outer_json_fails_without_a_second_generation(self):
        client, requests = self.client_returning(text="not JSON")
        with self.assertRaises(APIError):
            client.complete(self.cfg, self.messages, stage="extract", json_mode=True)
        self.assertEqual(len(requests), 1)

    def test_noncompleted_or_empty_generations_remain_failures(self):
        cases = [(reason, "partial") for reason in ("length", "content_filter", "error", "tool_calls", None)]
        cases += [("stop", value) for value in (None, "", "   ", ["not text"])]
        for reason, content in cases:
            with self.subTest(reason=reason, content=content):
                payload = completed(choices=[{"finish_reason": reason,
                    "message": {"content": content, "reasoning": "PRIVATE-REASONING"}}])
                client, requests = self.client_returning(payload)
                with self.assertRaises(APIError):
                    client.complete(self.cfg, self.messages, stage="answer")
                self.assertEqual(len(requests), 1)
                self.assertEqual(client.receipts[0]["status"], "failed")

    def test_network_exception_is_redacted_and_not_retried(self):
        requests = []

        def handle(request):
            requests.append(request)
            raise httpx.ReadTimeout("SECRET-NETWORK-DETAILS", request=request)

        client = ChatClient(transport=httpx.MockTransport(handle))
        with self.assertRaises(APIError) as failure:
            client.complete(self.cfg, self.messages, stage="extract")
        self.assertEqual(len(requests), 1)
        self.assertNotIn("SECRET-NETWORK-DETAILS", str(failure.exception))
        self.assertEqual(client.receipts[0]["http_requests"], 1)

    def test_dated_alias_can_be_recorded_or_explicitly_allowed(self):
        resolved = "openai/gpt-6-luna-2026-09-22"
        client, _ = self.client_returning(completed(model=resolved))
        result = client.complete(self.cfg, self.messages, stage="answer")
        self.assertEqual(result.receipt["returned_model"], resolved)
        self.assertEqual(result.receipt["identity_status"], "provider_resolved_or_unreported")
        self.cfg.expected_returned_models = [resolved]
        client.complete(self.cfg, self.messages, stage="answer")

    def test_explicit_model_allowlist_blocks_an_unexpected_model(self):
        client, requests = self.client_returning(completed(model="another/model"))
        cfg = ModelConfig(expected_returned_models=["openai/gpt-6-luna"])
        with self.assertRaises(APIError):
            client.complete(cfg, self.messages, stage="answer")
        self.assertEqual(len(requests), 1)

    def test_nonfinite_usage_does_not_make_receipts_unserializable(self):
        client, _ = self.client_returning(text=json.dumps(completed(
            usage={"prompt_tokens": 12, "cost": float("nan"), "total_tokens": float("inf")}
        ), allow_nan=True))
        receipt = client.complete(self.cfg, self.messages, stage="answer").receipt
        self.assertEqual(receipt["usage"]["prompt_tokens"], 12)
        self.assertNotIn("cost", receipt["usage"])
        self.assertNotIn("total_tokens", receipt["usage"])
        json.dumps(receipt, allow_nan=False)


class CredentialAndConfigTests(unittest.TestCase):
    def test_environment_key_takes_precedence_over_private_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            keyfile = Path(tmp) / "credential"
            keyfile.write_text("file-test-key\n", encoding="utf-8")
            cfg = ModelConfig(api_key_file=str(keyfile))
            with patch.dict(os.environ, {"OPENROUTER_API_KEY": " env-test-key \n"}, clear=True):
                self.assertEqual(resolve_api_key(cfg), "env-test-key")
            with patch.dict(os.environ, {}, clear=True):
                self.assertEqual(resolve_api_key(cfg), "file-test-key")
            identity = json.dumps(cfg.identity())
            self.assertNotIn(str(keyfile), identity)
            self.assertNotIn("file-test-key", identity)

    def test_key_file_can_be_selected_by_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            keyfile = Path(tmp) / "credential"
            keyfile.write_text("selected-file-key", encoding="utf-8")
            with patch.dict(os.environ, {"OPENROUTER_API_KEY_FILE": str(keyfile)}, clear=True):
                self.assertEqual(resolve_api_key(ModelConfig()), "selected-file-key")

    def test_missing_credentials_never_send_a_request(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            cfg = ModelConfig(api_key_file=str(Path(tmp) / "does-not-exist"))
            requests = []
            client = ChatClient(transport=httpx.MockTransport(lambda request: requests.append(request)))
            with self.assertRaises(APIError) as failure:
                client.complete(cfg, [{"role": "user", "content": "Hello"}], stage="answer")
            self.assertEqual(requests, [])
            self.assertEqual(client.receipts[0]["http_requests"], 0)
            self.assertNotIn(tmp, str(failure.exception))

    def test_unknown_or_implicit_fallback_settings_are_rejected(self):
        for request_options in ({"models": ["another/model"]}, {"plugins": []},
                                {"provider": {"allow_fallbacks": True}},
                                {"provider": {"require_parameters": False}}):
            with self.subTest(options=request_options), self.assertRaises(ValueError):
                ModelConfig(request_options=request_options)
        with self.assertRaises(ValueError):
            Config.from_dict({"extractorr": {}})
        with self.assertRaises(ValueError):
            Config.from_dict({"extractor": {"max_retries": 4}})
        with self.assertRaises(ValueError):
            Config.from_dict({"use_distill": "false"})


if __name__ == "__main__":
    unittest.main()
