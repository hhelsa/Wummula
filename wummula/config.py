"""Configuration: .env (secrets) + config/*.yaml (everything else)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"


@dataclass(frozen=True)
class SunbirdSettings:
    base_url: str
    chat_path: str
    model: str
    timeout_seconds: float = 25.0
    max_retries: int = 2
    backoff_base_seconds: float = 1.0
    max_backoff_seconds: float = 8.0
    temperature: float = 0.3
    max_tokens: int = 400

    @property
    def chat_url(self) -> str:
        return self.base_url.rstrip("/") + "/" + self.chat_path.lstrip("/")


@dataclass(frozen=True)
class RetrievalSettings:
    dataset_path: Path
    index_path: Path
    columns: dict[str, Any]
    top_k: int = 3
    min_similarity: float = 0.15
    max_answer_chars: int = 700
    context_short_message_words: int = 8


@dataclass(frozen=True)
class GenerationSettings:
    mode: str = "english_then_translate"
    reply_temperature: float = 0.6


@dataclass(frozen=True)
class CrisisSettings:
    keywords_path: Path
    unsafe_output_patterns_path: Path
    use_llm_classifier: bool = True


@dataclass(frozen=True)
class Settings:
    sunbird: SunbirdSettings
    retrieval: RetrievalSettings
    crisis: CrisisSettings
    generation: GenerationSettings = field(default_factory=GenerationSettings)
    max_message_chars: int = 1000
    max_history_messages: int = 8
    request_budget_seconds: float = 50.0
    cors_origins: list[str] = field(default_factory=list)
    debug_logging: bool = False
    api_key: str | None = None


def _path(p: str) -> Path:
    path = Path(p)
    return path if path.is_absolute() else ROOT / path


def _env_bool(name: str) -> bool | None:
    val = os.environ.get(name)
    if val is None:
        return None
    return val.strip().lower() in {"1", "true", "yes", "on"}


def load_yaml(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_settings(path: Path | None = None) -> Settings:
    load_dotenv(ROOT / ".env")
    path = path or Path(os.environ.get("WUMMULA_SETTINGS") or CONFIG_DIR / "settings.yaml")
    raw = load_yaml(path)
    r, c = raw["retrieval"], raw["crisis"]
    limits, privacy = raw.get("limits", {}), raw.get("privacy", {})
    debug_env = _env_bool("WUMMULA_DEBUG_LOGGING")
    return Settings(
        sunbird=SunbirdSettings(**raw["sunbird"]),
        retrieval=RetrievalSettings(
            dataset_path=_path(r["dataset_path"]),
            index_path=_path(r["index_path"]),
            columns=r.get("columns", {}),
            top_k=int(r.get("top_k", 3)),
            min_similarity=float(r.get("min_similarity", 0.15)),
            max_answer_chars=int(r.get("max_answer_chars", 700)),
            context_short_message_words=int(r.get("context_short_message_words", 8)),
        ),
        generation=GenerationSettings(**raw.get("generation", {})),
        crisis=CrisisSettings(
            keywords_path=_path(c["keywords_path"]),
            unsafe_output_patterns_path=_path(c["unsafe_output_patterns_path"]),
            use_llm_classifier=bool(c.get("use_llm_classifier", True)),
        ),
        max_message_chars=int(limits.get("max_message_chars", 1000)),
        max_history_messages=int(limits.get("max_history_messages", 8)),
        request_budget_seconds=float(limits.get("request_budget_seconds", 50)),
        cors_origins=list(raw.get("api", {}).get("cors_origins", [])),
        debug_logging=debug_env if debug_env is not None else bool(privacy.get("debug_logging", False)),
        api_key=os.environ.get("SUNBIRD_API_KEY") or None,
    )


def load_messages(path: Path | None = None) -> dict[str, dict[str, str]]:
    return load_yaml(path or CONFIG_DIR / "messages.yaml")


def load_resources(path: Path | None = None) -> list[dict[str, Any]]:
    return load_yaml(path or CONFIG_DIR / "support_resources.yaml").get("resources", [])
