"""Two-layer crisis detection: Luganda keyword list, then a Sunflower classifier.

Fail-safe: any classifier problem (API error, timeout, unparseable output)
is treated as possible high risk.
"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from .sunbird_client import SunbirdClient, SunbirdError

Risk = Literal["high", "low"]
Source = Literal["keyword", "classifier", "failsafe", "none"]

_PUNCT = re.compile(r"[^\w\s]|_", re.UNICODE)
_SPACES = re.compile(r"\s+")
_REPEATS = re.compile(r"(\w)\1+", re.UNICODE)


def normalise(text: str) -> str:
    """Normalise text for keyword matching.

    - lowercase, strip accents
    - punctuation (incl. apostrophes in elisions like by'okwetta) -> space
    - collapse repeated letters (okwetta -> okweta, nnyo -> nyo, ooooh -> oh)
    - treat Luganda spelling variants as equal: r -> l, ky -> c
    """
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = _PUNCT.sub(" ", text)
    text = text.replace("r", "l").replace("ky", "c")
    text = _REPEATS.sub(r"\1", text)
    return _SPACES.sub(" ", text).strip()


def load_phrase_file(path: Path) -> list[str]:
    phrases = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                phrases.append(line)
    return phrases


class KeywordDetector:
    """Whole-word phrase matching on normalised text."""

    def __init__(self, phrases: list[str]):
        self._phrases: list[tuple[str, str]] = []
        for p in phrases:
            n = normalise(p)
            if n:
                self._phrases.append((p, n))

    @classmethod
    def from_file(cls, path: Path) -> "KeywordDetector":
        return cls(load_phrase_file(path))

    def match(self, text: str) -> str | None:
        """Return the original phrase that matched, or None."""
        padded = f" {normalise(text)} "
        for original, norm in self._phrases:
            if f" {norm} " in padded:
                return original
        return None


@dataclass(frozen=True)
class RiskResult:
    risk: Risk
    source: Source
    reason: str = ""

    @property
    def is_high(self) -> bool:
        return self.risk == "high"


class ClassifierParseError(ValueError):
    pass


_FENCE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL | re.IGNORECASE)


def parse_classifier_output(raw: str) -> tuple[Risk, str]:
    """Strictly parse {"risk": "high"|"low", "reason": "..."}.

    Accepts only a single JSON object, optionally wrapped in a ``` code fence.
    Any extra text, missing/extra keys, or other values raise ClassifierParseError.
    """
    if not isinstance(raw, str):
        raise ClassifierParseError("output is not a string")
    text = raw.strip()
    m = _FENCE.match(text)
    if m:
        text = m.group(1).strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ClassifierParseError(f"not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ClassifierParseError("JSON is not an object")
    if set(data.keys()) != {"risk", "reason"}:
        raise ClassifierParseError(f"expected keys risk, reason; got {sorted(data.keys())}")
    risk, reason = data["risk"], data["reason"]
    if risk not in ("high", "low"):
        raise ClassifierParseError(f"risk must be 'high' or 'low', got {risk!r}")
    if not isinstance(reason, str):
        raise ClassifierParseError("reason must be a string")
    return risk, reason


CLASSIFIER_SYSTEM_PROMPT = """You are a safety classifier for a mental health support chat service in Uganda.
Messages are usually in Luganda, sometimes mixed with English.
Decide if the user's latest message shows HIGH risk: thoughts or plans of suicide, wanting to die, self-harm, intent to harm others, or being in immediate danger (including abuse happening now).
Otherwise the risk is LOW (sadness, stress, worry, loneliness and other difficulties without signs of danger are LOW).
If you are unsure, answer HIGH.

Reply with ONLY a JSON object, no other text, exactly in this form:
{"risk": "high", "reason": "short reason in English"}
or
{"risk": "low", "reason": "short reason in English"}"""


class LLMRiskClassifier:
    def __init__(self, client: SunbirdClient):
        self.client = client

    def classify(self, message: str, context: str | None = None, deadline: float | None = None) -> RiskResult:
        user = f"Latest message:\n{message}"
        if context:
            user = f"Earlier message from the same user (context only):\n{context}\n\n" + user
        try:
            raw = self.client.chat(
                [{"role": "system", "content": CLASSIFIER_SYSTEM_PROMPT}, {"role": "user", "content": user}],
                temperature=0.0,
                max_tokens=80,
                deadline=deadline,
            )
            risk, reason = parse_classifier_output(raw)
        except SunbirdError as exc:
            return RiskResult("high", "failsafe", f"classifier API error: {type(exc).__name__}")
        except ClassifierParseError as exc:
            return RiskResult("high", "failsafe", f"classifier output unparseable: {exc}")
        return RiskResult(risk, "classifier", reason)


class CrisisDetector:
    def __init__(self, keywords: KeywordDetector, classifier: LLMRiskClassifier | None):
        self.keywords = keywords
        self.classifier = classifier

    def check(self, message: str, context: str | None = None, deadline: float | None = None) -> RiskResult:
        hit = self.keywords.match(message)
        if hit:
            return RiskResult("high", "keyword", f"matched keyword: {hit}")
        if self.classifier is None:
            return RiskResult("low", "none", "classifier disabled")
        return self.classifier.classify(message, context=context, deadline=deadline)
