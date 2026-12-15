"""Explicit role configuration. Unknown options are errors, never silently dropped."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
import math
from typing import Any

OPENROUTER = "https://openrouter.ai/api/v1"


@dataclass
class ModelConfig:
    model: str = "openai/gpt-6-luna"
    base_url: str = OPENROUTER
    api_key_env: str = "OPENROUTER_API_KEY"
    api_key_file_env: str = "OPENROUTER_API_KEY_FILE"
    api_key_file: str | None = None
    revision: str = "provider-alias-unpinned"
    temperature: float | None = None
    timeout: float = 180.0
    trust_env: bool = True
    request_options: dict[str, Any] = field(default_factory=dict)
    expected_returned_models: list[str] = field(default_factory=list)

    def __post_init__(self):
        if not isinstance(self.model, str) or not self.model.strip() or not isinstance(self.base_url, str) or not self.base_url.startswith(("https://", "http://")):
            raise ValueError("model and a complete HTTP(S) base_url are required")
        if type(self.timeout) not in (int, float) or not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ValueError("timeout must be positive")
        if not isinstance(self.trust_env, bool):
            raise ValueError("trust_env must be a boolean")
        if self.temperature is not None and (type(self.temperature) not in (int, float)
                or not math.isfinite(self.temperature) or not 0 <= self.temperature <= 2):
            raise ValueError("temperature must be null or a finite number between zero and two")
        if not isinstance(self.expected_returned_models, list) or any(
                not isinstance(x, str) or not x.strip() for x in self.expected_returned_models):
            raise ValueError("expected_returned_models must be a list of model identifiers")
        if not isinstance(self.request_options, dict):
            raise ValueError("request_options must be an object")
        allowed = {"reasoning", "seed", "top_p", "provider", "max_tokens"}
        unknown = set(self.request_options) - allowed
        if unknown:
            raise ValueError(f"Unsupported request_options: {sorted(unknown)}")
        provider = self.request_options.get("provider", {})
        if not isinstance(provider, dict):
            raise ValueError("request_options.provider must be an object")
        if provider.get("allow_fallbacks") is True:
            raise ValueError("Provider fallbacks are disabled for explicit call accounting")
        if provider.get("require_parameters") is False:
            raise ValueError("Requested parameters must not be silently ignored")

    def identity(self) -> dict[str, Any]:
        # No key contents or private file locations in cache/receipt identities.
        return {"model": self.model, "base_url": self.base_url.rstrip("/"),
                "revision": self.revision, "temperature": self.temperature,
                "request_options": self.request_options,
                "expected_returned_models": self.expected_returned_models}


@dataclass
class EmbeddingConfig(ModelConfig):
    model: str = "openai/text-embedding-3-small"
    enabled: bool = True
    dims: int | None = 1536
    batch_size: int = 64

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.enabled, bool):
            raise ValueError("embeddings.enabled must be a boolean")
        if type(self.batch_size) is not int or self.batch_size < 1 or (self.dims is not None and (type(self.dims) is not int or self.dims < 1)):
            raise ValueError("Embedding dimensions and batch size must be positive")
        if self.request_options:
            raise ValueError("Embedding request_options are not supported")

    def identity(self) -> dict[str, Any]:
        return {**super().identity(), "expected_dims": self.dims}


@dataclass
class RetrievalConfig:
    k: int = 40
    neighbor_turns: int = 1

    def __post_init__(self):
        if type(self.k) is not int or type(self.neighbor_turns) is not int or self.k < 1 or self.neighbor_turns < 0:
            raise ValueError("retrieval.k must be positive; neighbor_turns cannot be negative")


@dataclass
class PipelineConfig:
    partial_validation: bool = False
    span_sources: bool = False
    history: str = "off"
    history_k: int = 5
    compiler: bool = False
    lexical: bool = False
    structured_brief: bool = False
    refocus: bool = False
    direct_on_invalid_brief: bool = False
    normalize_citations: bool = False

    def __post_init__(self):
        if self.history not in ("off", "previous", "retrieve"):
            raise ValueError("pipeline.history must be off, previous, or retrieve")
        if type(self.history_k) is not int or self.history_k < 1:
            raise ValueError("history_k must be a positive integer")
        for option in fields(self):
            if option.name not in {"history", "history_k"} and type(getattr(self, option.name)) is not bool:
                raise ValueError(f"{option.name} must be boolean")
        if self.history != "off" and not self.span_sources:
            raise ValueError("Historical context requires scoped span sources")
        if self.span_sources and not self.partial_validation:
            raise ValueError("Span sources require component validation")


@dataclass
class StorageConfig:
    path: str = "./data/mnemo_luna.sqlite3"

    def __post_init__(self):
        if not isinstance(self.path, str) or not self.path.strip():
            raise ValueError("storage.path must be a nonempty string")


def _section(cls, value, defaults=None):
    if value is None:
        value = {}
    if not isinstance(value, dict):
        raise ValueError(f"{cls.__name__} must be a JSON object")
    unknown = set(value) - {f.name for f in fields(cls)}
    if unknown:
        raise ValueError(f"Unknown {cls.__name__} fields: {sorted(unknown)}")
    return cls(**{**(defaults or {}), **value})


@dataclass
class Config:
    extractor: ModelConfig = field(default_factory=ModelConfig)
    distiller: ModelConfig = field(default_factory=ModelConfig)
    reader: ModelConfig = field(default_factory=lambda: ModelConfig(
        model="openai/gpt-4o-mini", temperature=0.0))
    embeddings: EmbeddingConfig = field(default_factory=EmbeddingConfig)
    retrieval: RetrievalConfig = field(default_factory=RetrievalConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    pipeline: PipelineConfig = field(default_factory=PipelineConfig)
    use_distill: bool = False
    statement_annotations: bool = True

    @classmethod
    def from_dict(cls, value: dict[str, Any] | None = None) -> "Config":
        d = dict(value or {})
        unknown = set(d) - {f.name for f in fields(cls)}
        if unknown:
            raise ValueError(f"Unknown configuration sections: {sorted(unknown)}")
        if "use_distill" in d and not isinstance(d["use_distill"], bool):
            raise ValueError("use_distill must be a boolean")
        if "statement_annotations" in d and not isinstance(d["statement_annotations"], bool):
            raise ValueError("statement_annotations must be a boolean")
        return cls(
            extractor=_section(ModelConfig, d.get("extractor")),
            distiller=_section(ModelConfig, d.get("distiller")),
            reader=_section(ModelConfig, d.get("reader"),
                            {"model": "openai/gpt-4o-mini", "temperature": 0.0}),
            embeddings=_section(EmbeddingConfig, d.get("embeddings")),
            retrieval=_section(RetrievalConfig, d.get("retrieval")),
            storage=_section(StorageConfig, d.get("storage")),
            pipeline=_section(PipelineConfig, d.get("pipeline")),
            use_distill=d.get("use_distill", False),
            statement_annotations=d.get("statement_annotations", True))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
