"""Strict OpenAI-compatible transport for the Gemma memory lab.

This is a new implementation, not a copy of the internal mnemo client. Credentials
are environment-only; exceptions never include response bodies or credentials.
No generation length is imposed unless an operational limit is explicitly set.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import socket
import time
from dataclasses import dataclass, field, fields
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener

import numpy as np


class ConfigurationError(ValueError):
    """An endpoint or experiment configuration is incomplete or inconsistent."""


class TransportError(RuntimeError):
    """A request failed before a usable provider response was received."""


class InvalidResponseError(RuntimeError):
    """The provider returned malformed, unsupported, or empty data."""


class IncompleteGenerationError(InvalidResponseError):
    """The provider did not finish producing a complete textual response."""


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _reject_constant(value: str) -> None:
    raise ValueError("Non-finite JSON number")


def parse_json(text: str) -> Any:
    """Parse JSON, allowing one complete Markdown fence but no surrounding prose.

    Invalid JSON is a failed generation, never an empty success or silent repair.
    The caller remains responsible for validating its expected schema.
    """
    if not isinstance(text, str) or not text.strip():
        raise InvalidResponseError("The response did not contain JSON text")
    payload = text.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*\n?(.*?)\n?```", payload,
                          flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        payload = fenced.group(1).strip()
    try:
        return json.loads(payload, parse_constant=_reject_constant)
    except (ValueError, TypeError) as exc:
        raise InvalidResponseError("The response was not valid JSON") from None


@dataclass(frozen=True)
class Endpoint:
    base_url_env: str
    revision: str
    api_key_env: str | None = None
    model_env: str | None = None
    model: str | None = None
    timeout: float = 600.0
    extra_body: dict[str, Any] = field(default_factory=dict)
    max_retries: int = 0
    temperature: float | None = 0.0
    max_tokens: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.base_url_env, str) or not self.base_url_env.strip():
            raise ConfigurationError("base_url_env must name an environment variable")
        if not isinstance(self.revision, str) or not self.revision.strip():
            raise ConfigurationError("Declare a nonempty model revision, or 'unverified'")
        if bool(self.model) == bool(self.model_env):
            raise ConfigurationError("Set exactly one of model or model_env")
        if self.model is not None and not isinstance(self.model, str):
            raise ConfigurationError("model must be a string")
        if self.model_env is not None and not isinstance(self.model_env, str):
            raise ConfigurationError("model_env must name an environment variable")
        if self.api_key_env is not None and (not isinstance(self.api_key_env, str)
                                            or not self.api_key_env.strip()):
            raise ConfigurationError("api_key_env must name an environment variable")
        if not isinstance(self.timeout, (int, float)) or not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ConfigurationError("timeout must be a positive finite number")
        if isinstance(self.max_retries, bool) or not isinstance(self.max_retries, int) or self.max_retries < 0:
            raise ConfigurationError("max_retries must be a nonnegative integer")
        if self.temperature is not None and (not isinstance(self.temperature, (int, float))
                                             or not math.isfinite(self.temperature)):
            raise ConfigurationError("temperature must be finite or null")
        if self.max_tokens is not None and (isinstance(self.max_tokens, bool)
                                           or not isinstance(self.max_tokens, int)
                                           or self.max_tokens <= 0):
            raise ConfigurationError("max_tokens must be a positive integer or null")
        if not isinstance(self.extra_body, dict):
            raise ConfigurationError("extra_body must be a JSON object")
        reserved = {"model", "messages", "input", "stream", "n", "temperature",
                    "max_tokens", "max_completion_tokens", "response_format"}
        if reserved.intersection(self.extra_body):
            raise ConfigurationError("extra_body cannot override core request fields")
        try:
            _canonical(self.extra_body)
        except (TypeError, ValueError):
            raise ConfigurationError("extra_body must contain finite JSON values") from None

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Endpoint":
        if not isinstance(value, dict):
            raise ConfigurationError("Endpoint configuration must be an object")
        names = {f.name for f in fields(cls)}
        unknown = set(value) - names
        if unknown:
            raise ConfigurationError("Unknown endpoint fields: " + ", ".join(sorted(unknown)))
        try:
            return cls(**value)
        except TypeError:
            raise ConfigurationError("Endpoint needs base_url_env and an explicit revision") from None

    @property
    def base_url(self) -> str:
        value = os.environ.get(self.base_url_env, "").strip().rstrip("/")
        if not value:
            raise ConfigurationError(f"Set environment variable {self.base_url_env}")
        parsed = urlsplit(value)
        if (parsed.scheme not in {"http", "https"} or not parsed.hostname
                or parsed.username or parsed.password or parsed.query or parsed.fragment):
            raise ConfigurationError("Endpoint URL must be an HTTP(S) base URL without embedded credentials or query")
        return value

    @property
    def model_name(self) -> str:
        value = os.environ.get(self.model_env, "") if self.model_env else self.model
        if not isinstance(value, str) or not value.strip():
            raise ConfigurationError(f"Set a model name via {self.model_env or 'model'}")
        return value.strip()

    @property
    def api_key(self) -> str:
        if self.api_key_env is None:
            return "none"
        value = os.environ.get(self.api_key_env, "").strip()
        if not value:
            raise ConfigurationError(f"Set environment variable {self.api_key_env}; use 'none' for a keyless endpoint")
        return value

    def identity(self) -> dict[str, Any]:
        """Public computation identity; never includes keys or the private URL."""
        return {
            "protocol": "openai-compatible-v1",
            "base_url_sha256": hashlib.sha256(self.base_url.encode("utf-8")).hexdigest(),
            "model": self.model_name,
            "revision": self.revision,
            "revision_status": ("unverified" if self.revision.strip().lower() == "unverified"
                                else "declared"),
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "extra_body": self.extra_body,
        }

    def fingerprint(self) -> str:
        return _digest(self.identity())


class _Client:
    def __init__(self, endpoint: Endpoint, *, opener: Any = None,
                 sleep: Any = time.sleep):
        self.endpoint = endpoint
        # Explicitly ignore ALL_PROXY/HTTPS_PROXY and related process variables.
        self._opener = opener if opener is not None else build_opener(ProxyHandler({}))
        self._sleep = sleep

    def identity(self) -> dict[str, Any]:
        return self.endpoint.identity()

    def fingerprint(self) -> str:
        return self.endpoint.fingerprint()

    def _request(self, method: str, path: str, payload: Any = None) -> dict[str, Any]:
        body = None if payload is None else _canonical(payload).encode("utf-8")
        request = Request(self.endpoint.base_url + "/" + path.lstrip("/"),
                          data=body, method=method,
                          headers={"Authorization": "Bearer " + self.endpoint.api_key,
                                   "Content-Type": "application/json",
                                   "Accept": "application/json"})
        for attempt in range(self.endpoint.max_retries + 1):
            try:
                with self._opener.open(request, timeout=self.endpoint.timeout) as response:
                    raw = response.read()
                try:
                    data = json.loads(raw.decode("utf-8"), parse_constant=_reject_constant)
                except (ValueError, UnicodeError, AttributeError):
                    raise InvalidResponseError("Endpoint returned invalid JSON") from None
                if not isinstance(data, dict):
                    raise InvalidResponseError("Endpoint response must be a JSON object")
                if "error" in data:
                    raise InvalidResponseError("Endpoint returned an error object")
                return data
            except HTTPError as exc:
                code = exc.code
                exc.close()
                retryable = code == 429 or 500 <= code <= 599
                if not retryable or attempt >= self.endpoint.max_retries:
                    raise TransportError(f"Endpoint HTTP failure ({code})") from None
            except (URLError, TimeoutError, socket.timeout, ConnectionError, OSError):
                if attempt >= self.endpoint.max_retries:
                    raise TransportError("Endpoint connection failed or timed out") from None
            self._sleep(min(2 ** attempt, 8))
        raise TransportError("Endpoint request failed")  # defensive; loop always exits above

    def model_records(self):
        data = self._request("GET", "models").get("data")
        if not isinstance(data, list) or any(not isinstance(d, dict)
                                             or not isinstance(d.get("id"), str)
                                             or not d["id"].strip() for d in data):
            raise InvalidResponseError("Model listing lacks valid model IDs")
        return data

    def models(self) -> list[str]:
        return sorted({d["id"] for d in self.model_records()})


class ChatClient(_Client):
    def chat(self, messages: list[dict[str, Any]], response_json: bool = False) -> dict[str, Any]:
        if not isinstance(messages, list) or not messages:
            raise ConfigurationError("chat requires a nonempty message list")
        for message in messages:
            if (not isinstance(message, dict)
                    or message.get("role") not in {"system", "developer", "user", "assistant", "tool"}
                    or not isinstance(message.get("content"), (str, list))):
                raise ConfigurationError("Each chat message needs a role and textual or multipart content")
        payload: dict[str, Any] = {"model": self.endpoint.model_name, "messages": messages,
                                   **self.endpoint.extra_body}
        if self.endpoint.temperature is not None:
            payload["temperature"] = self.endpoint.temperature
        if self.endpoint.max_tokens is not None:
            payload["max_tokens"] = self.endpoint.max_tokens
        if response_json:
            payload["response_format"] = {"type": "json_object"}
        data = self._request("POST", "chat/completions", payload)
        choices = data.get("choices")
        if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
            raise InvalidResponseError("Expected exactly one chat choice")
        choice = choices[0]
        finish_reason = choice.get("finish_reason")
        if finish_reason != "stop":
            # Hidden reasoning without content, truncation, refusal filters, and
            # tool-call completions are not accepted as successful textual answers.
            raise IncompleteGenerationError("Chat generation did not finish with a complete textual response")
        message = choice.get("message")
        if not isinstance(message, dict):
            raise InvalidResponseError("Chat choice lacks a message")
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise InvalidResponseError("Chat completion is empty; reasoning-only output is not an answer")
        if re.match(r"^\s*(?:<think>|<\|channel>thought)", content, re.I):
            raise IncompleteGenerationError("Unexpected reasoning markup in final content")
        if message.get("refusal"):
            raise InvalidResponseError("Endpoint returned a refusal instead of the requested output")
        if response_json:
            parse_json(content)
        usage = data.get("usage") or {}
        if not isinstance(usage, dict):
            raise InvalidResponseError("Chat usage metadata must be an object")
        return {"content": content.strip(), "usage": usage,
                "model": data.get("model") or self.endpoint.model_name,
                "reported_model": data.get("model"),
                "reasoning_present": bool(message.get("reasoning_content") or message.get("reasoning")),
                "finish_reason": finish_reason}


class EmbeddingClient(_Client):
    def __init__(self, endpoint: Endpoint, *, batch_size: int = 64,
                 expected_dims: int | None = None, opener: Any = None,
                 sleep: Any = time.sleep):
        super().__init__(endpoint, opener=opener, sleep=sleep)
        if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size <= 0:
            raise ConfigurationError("Embedding batch_size must be a positive integer")
        if expected_dims is not None and (isinstance(expected_dims, bool)
                                         or not isinstance(expected_dims, int)
                                         or expected_dims <= 0):
            raise ConfigurationError("expected_dims must be a positive integer")
        self.batch_size = batch_size
        self.expected_dims = expected_dims

    def identity(self) -> dict[str, Any]:
        # Generation parameters do not affect an embeddings request. extra_body
        # does, so it remains part of the computation identity.
        endpoint = self.endpoint.identity()
        endpoint.pop("temperature")
        endpoint.pop("max_tokens")
        return {**endpoint, "operation": "embeddings", "expected_dims": self.expected_dims}

    def fingerprint(self) -> str:
        return _digest(self.identity())

    def embed(self, texts: list[str]) -> np.ndarray:
        if not isinstance(texts, list) or any(not isinstance(t, str) for t in texts):
            raise ConfigurationError("Embedding inputs must be a list of strings")
        if not texts:
            return np.empty((0, self.expected_dims or 0), dtype=np.float32)
        chunks: list[np.ndarray] = []
        dims = self.expected_dims
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]
            payload = {"model": self.endpoint.model_name, "input": batch,
                       **self.endpoint.extra_body}
            data = self._request("POST", "embeddings", payload).get("data")
            if not isinstance(data, list) or len(data) != len(batch):
                raise InvalidResponseError("Embedding response has the wrong number of rows")
            rows: list[Any] = [None] * len(batch)
            for row in data:
                if not isinstance(row, dict):
                    raise InvalidResponseError("Embedding row must be an object")
                index = row.get("index")
                if (isinstance(index, bool) or not isinstance(index, int)
                        or not 0 <= index < len(batch) or rows[index] is not None):
                    raise InvalidResponseError("Embedding row indices are missing, duplicated, or out of range")
                rows[index] = row.get("embedding")
            try:
                vectors = np.asarray(rows, dtype=np.float32)
            except (ValueError, TypeError):
                raise InvalidResponseError("Embedding vectors have an invalid shape or values") from None
            if (vectors.ndim != 2 or vectors.shape[0] != len(batch)
                    or vectors.shape[1] == 0 or not np.isfinite(vectors).all()):
                raise InvalidResponseError("Embedding vectors must be a finite nonempty matrix")
            if dims is None:
                dims = vectors.shape[1]
            if vectors.shape[1] != dims:
                raise InvalidResponseError("Embedding dimensions do not match the declared or previous batch dimensions")
            chunks.append(vectors)
        return np.concatenate(chunks, axis=0)
