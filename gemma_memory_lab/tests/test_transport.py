"""Offline protocol checks; no provider calls or benchmark score claims."""
from __future__ import annotations

import io
import json
import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import numpy as np

from gemma_memory_lab.transport import (
    ChatClient, ConfigurationError, EmbeddingClient, Endpoint,
    IncompleteGenerationError, InvalidResponseError, TransportError, parse_json,
)


def completion(content="Seoul", reason="stop", **message_fields):
    return {"model": "test-gemma", "usage": {"prompt_tokens": 3},
            "choices": [{"finish_reason": reason,
                         "message": {"content": content, **message_fields}}]}


class FakeOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return io.BytesIO(item if isinstance(item, bytes) else json.dumps(item).encode())


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "LAB_TEST_URL": "http://127.0.0.1:9999/v1",
            "LAB_TEST_MODEL": "test-gemma",
            "LAB_TEST_KEY": "private-test-key",
        })
        self.env.start()
        self.addCleanup(self.env.stop)

    def endpoint(self, **kwargs):
        return Endpoint.from_dict({"base_url_env": "LAB_TEST_URL", "api_key_env": "LAB_TEST_KEY",
                                   "model_env": "LAB_TEST_MODEL", "revision": "test-revision", **kwargs})

    def test_complete_response_and_no_implicit_generation_cap(self):
        opener = FakeOpener([completion()])
        client = ChatClient(self.endpoint(extra_body={"chat_template_kwargs": {"enable_thinking": False}}),
                            opener=opener)
        answer = client.chat([{"role": "user", "content": "Where?"}])
        self.assertEqual(answer["content"], "Seoul")
        self.assertEqual(answer["finish_reason"], "stop")
        request, timeout = opener.requests[0]
        body = json.loads(request.data)
        self.assertNotIn("max_tokens", body)
        self.assertEqual(body["chat_template_kwargs"], {"enable_thinking": False})
        self.assertEqual(timeout, 600)
        self.assertTrue(request.full_url.endswith("/v1/chat/completions"))

    def test_operational_cap_is_only_sent_when_declared(self):
        opener = FakeOpener([completion()])
        ChatClient(self.endpoint(max_tokens=256, temperature=None), opener=opener).chat(
            [{"role": "user", "content": "test"}])
        body = json.loads(opener.requests[0][0].data)
        self.assertEqual(body["max_tokens"], 256)
        self.assertNotIn("temperature", body)

    def test_reasoning_only_output_is_failure(self):
        with self.assertRaises(InvalidResponseError):
            ChatClient(self.endpoint(), opener=FakeOpener([
                completion(None, reasoning="hidden thinking")
            ])).chat([{"role": "user", "content": "test"}])

    def test_truncated_output_is_failure_even_if_nonempty(self):
        with self.assertRaises(IncompleteGenerationError):
            ChatClient(self.endpoint(), opener=FakeOpener([
                completion("Partial answer", reason="length")
            ])).chat([{"role": "user", "content": "test"}])

    def test_inline_thinking_is_not_a_final_answer(self):
        for text in ("<think>still working", "<|channel>thought\nreasoning"):
            with self.assertRaises(IncompleteGenerationError):
                ChatClient(self.endpoint(), opener=FakeOpener([completion(text)])).chat(
                    [{"role": "user", "content": "test"}])

    def test_invalid_json_does_not_become_empty_success(self):
        opener = FakeOpener([completion("not JSON"), completion("{}")])
        client = ChatClient(self.endpoint(max_retries=2), opener=opener, sleep=lambda _: None)
        with self.assertRaises(InvalidResponseError):
            client.chat([{"role": "user", "content": "test"}], response_json=True)
        self.assertEqual(len(opener.requests), 1)

    def test_only_retryable_transport_error_retries(self):
        error = HTTPError("http://unused", 429, "private error body", {}, io.BytesIO(b"secret"))
        opener = FakeOpener([error, completion()])
        result = ChatClient(self.endpoint(max_retries=1), opener=opener, sleep=lambda _: None).chat(
            [{"role": "user", "content": "test"}])
        self.assertEqual(result["content"], "Seoul")
        self.assertEqual(len(opener.requests), 2)

    def test_nonretryable_http_error_is_sanitized(self):
        error = HTTPError("http://private-host", 401, "private-test-key", {}, io.BytesIO(b"secret"))
        opener = FakeOpener([error, completion()])
        with self.assertRaises(TransportError) as caught:
            ChatClient(self.endpoint(max_retries=2), opener=opener, sleep=lambda _: None).chat(
                [{"role": "user", "content": "test"}])
        self.assertNotIn("private", str(caught.exception))
        self.assertNotIn("secret", str(caught.exception))
        self.assertEqual(len(opener.requests), 1)

    def test_connection_error_is_sanitized(self):
        opener = FakeOpener([URLError("private-test-key")])
        with self.assertRaises(TransportError) as caught:
            ChatClient(self.endpoint(), opener=opener).models()
        self.assertNotIn("private-test-key", str(caught.exception))

    def test_models_and_identity(self):
        client = ChatClient(self.endpoint(), opener=FakeOpener([{"data": [{"id": "test-gemma"}]}]))
        self.assertEqual(client.models(), ["test-gemma"])
        identity = client.identity()
        self.assertEqual(identity["model"], "test-gemma")
        self.assertEqual(identity["revision_status"], "declared")
        serialized = json.dumps(identity)
        self.assertNotIn("private-test-key", serialized)
        self.assertNotIn("127.0.0.1", serialized)
        original = client.fingerprint()
        os.environ["LAB_TEST_KEY"] = "changed-secret"
        self.assertEqual(original, client.fingerprint())
        self.assertNotEqual(original, ChatClient(self.endpoint(revision="new-revision")).fingerprint())

    def test_revision_and_model_are_explicit(self):
        with self.assertRaises(ConfigurationError):
            Endpoint.from_dict({"base_url_env": "LAB_TEST_URL", "model": "gemma"})
        with self.assertRaises(ConfigurationError):
            self.endpoint(model="another-model")
        with self.assertRaises(ConfigurationError):
            self.endpoint(extra_body={"model": "override"})

    def test_embedding_rows_are_reordered_by_provider_index(self):
        client = EmbeddingClient(self.endpoint(), expected_dims=2, opener=FakeOpener([
            {"data": [{"index": 1, "embedding": [0, 1]}, {"index": 0, "embedding": [1, 0]}]}
        ]))
        np.testing.assert_array_equal(client.embed(["a", "b"]), [[1, 0], [0, 1]])

    def test_duplicate_embedding_index_is_failure(self):
        client = EmbeddingClient(self.endpoint(), opener=FakeOpener([
            {"data": [{"index": 0, "embedding": [1, 0]}, {"index": 0, "embedding": [0, 1]}]}
        ]))
        with self.assertRaises(InvalidResponseError):
            client.embed(["a", "b"])

    def test_embedding_batch_dimension_change_is_failure(self):
        client = EmbeddingClient(self.endpoint(), batch_size=1, opener=FakeOpener([
            {"data": [{"index": 0, "embedding": [1, 0]}]},
            {"data": [{"index": 0, "embedding": [1, 0, 1]}]},
        ]))
        with self.assertRaises(InvalidResponseError):
            client.embed(["a", "b"])

    def test_embedding_declared_dimensions_and_nonfinite_values(self):
        for response in [
            {"data": [{"index": 0, "embedding": [1, 0]}]},
            {"data": [{"index": 0, "embedding": [1, float("nan"), 2]}]},
        ]:
            client = EmbeddingClient(self.endpoint(), expected_dims=3, opener=FakeOpener([response]))
            with self.assertRaises(InvalidResponseError):
                client.embed(["a"])

    def test_json_parser_fences_and_rejects_extra_prose(self):
        self.assertEqual(parse_json('```json\n{"a": 1}\n```'), {"a": 1})
        for payload in ['before {"a": 1}', '{"a": NaN}', '', '{"a":']:
            with self.assertRaises(InvalidResponseError):
                parse_json(payload)


if __name__ == "__main__":
    unittest.main()
