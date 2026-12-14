"""One application HTTP request per generation, with safe receipts and no retries."""
from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx

from .config import ModelConfig


class APIError(RuntimeError):
    """Redacted operational failure; never includes request text, tokens or server body."""


def digest(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                     allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def resolve_api_key(cfg: ModelConfig) -> str:
    key = os.environ.get(cfg.api_key_env, "").strip()
    if key:
        return key
    filename = cfg.api_key_file or os.environ.get(cfg.api_key_file_env)
    if not filename and urlparse(cfg.base_url).hostname == "openrouter.ai":
        filename = "~/.config/openrouter/api_key"
    if filename:
        try:
            key = Path(filename).expanduser().read_text(encoding="utf-8").strip()
        except OSError:
            key = ""
        if key:
            return key
    raise APIError(f"Missing credentials. Set {cfg.api_key_env} or {cfg.api_key_file_env}.")


def is_openrouter(cfg: ModelConfig) -> bool:
    return urlparse(cfg.base_url).hostname == "openrouter.ai"


@dataclass
class Completion:
    text: str
    receipt: dict[str, Any]


class ChatClient:
    def __init__(self, *, transport: httpx.BaseTransport | None = None):
        self.transport = transport
        self.receipts: list[dict[str, Any]] = []

    def complete(self, cfg: ModelConfig, messages: list[dict[str, str]],
                 *, stage: str, json_mode: bool = False) -> Completion:
        body: dict[str, Any] = {"model": cfg.model, "messages": messages, "stream": False,
                               **cfg.request_options}
        if cfg.temperature is not None:
            body["temperature"] = cfg.temperature
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        if is_openrouter(cfg):
            body["provider"] = {**body.get("provider", {}), "allow_fallbacks": False,
                                "require_parameters": True}
        receipt: dict[str, Any] = {"stage": stage, "requested_model": cfg.model,
                                  "revision": cfg.revision,
                                  "request_sha256": digest(body), "http_requests": 0,
                                  "status": "not_sent"}
        self.receipts.append(receipt)
        try:
            key = resolve_api_key(cfg)
            # HTTPX defaults to retries=0. No redirects, healing plugin, SDK retry or model fallback.
            with httpx.Client(timeout=cfg.timeout, trust_env=cfg.trust_env,
                              transport=self.transport, follow_redirects=False) as client:
                receipt["http_requests"] = 1
                response = client.post(cfg.base_url.rstrip("/") + "/chat/completions",
                                       headers={"Authorization": f"Bearer {key}",
                                                "Content-Type": "application/json"}, json=body)
            receipt["http_status"] = response.status_code
            if not 200 <= response.status_code < 300:
                raise APIError(f"{stage}: HTTP {response.status_code}; no retry performed")
            try:
                data = response.json()
            except ValueError:
                raise APIError(f"{stage}: response was not JSON") from None
            if not isinstance(data, dict) or data.get("error"):
                raise APIError(f"{stage}: API returned an error payload")
            for name in ("id", "model", "provider"):
                if isinstance(data.get(name), str):
                    receipt[{"id": "generation_id", "model": "returned_model"}.get(name, name)] = data[name]
            if cfg.expected_returned_models and data.get("model") not in cfg.expected_returned_models:
                raise APIError(f"{stage}: returned model did not match the configured allowlist")
            receipt["identity_status"] = ("requested_alias_reported" if data.get("model") == cfg.model
                                          else "provider_resolved_or_unreported")
            choices = data.get("choices")
            if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
                raise APIError(f"{stage}: expected exactly one completion choice")
            choice = choices[0]
            reason = choice.get("finish_reason")
            receipt["finish_reason"] = reason
            if choice.get("error") or reason != "stop":
                raise APIError(f"{stage}: incomplete or non-text completion; no retry performed")
            message = choice.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            if not isinstance(content, str) or not content.strip():
                raise APIError(f"{stage}: empty or reasoning-only response")
            usage = data.get("usage", {})
            receipt["usage"] = {k: v for k, v in usage.items()
                                if k in {"prompt_tokens", "completion_tokens", "total_tokens", "cost"}
                                and type(v) in (int, float) and math.isfinite(v)} if isinstance(usage, dict) else {}
            receipt["status"] = "ok"
            return Completion(content.strip(), receipt)
        except APIError:
            receipt["status"] = "failed"
            raise
        except httpx.HTTPError:
            receipt["status"] = "failed"
            raise APIError(f"{stage}: network failure; no retry performed") from None
        except Exception:
            receipt["status"] = "failed"
            raise APIError(f"{stage}: invalid API response or client configuration") from None
