"""The per-message pipeline: crisis check -> translate -> retrieve -> generate -> output check."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable

from .config import Settings, load_messages, load_resources, load_settings
from .crisis import CrisisDetector, KeywordDetector, LLMRiskClassifier, RiskResult
from .generator import Generator
from .logging_setup import configure, log_text, logger
from .retrieval import Retriever, TfidfRetriever
from .sunbird_client import SunbirdClient, SunbirdError


@dataclass
class ChatResult:
    reply: str
    crisis: bool = False
    crisis_source: str | None = None   # keyword | classifier | failsafe | output_check
    resources: list[dict[str, Any]] = field(default_factory=list)
    disclaimer: dict[str, str] | None = None
    fallback: bool = False             # True when a fixed message was used instead of a generated one
    retrieval_matched: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "reply": self.reply,
            "crisis": self.crisis,
            "crisis_source": self.crisis_source,
            "resources": self.resources,
            "disclaimer": self.disclaimer,
            "fallback": self.fallback,
            "retrieval_matched": self.retrieval_matched,
        }


def _bilingual(entry: dict[str, str]) -> str:
    return f"{entry['lg'].strip()}\n\n({entry['en'].strip()})"


class Pipeline:
    def __init__(
        self,
        settings: Settings,
        crisis: CrisisDetector,
        retriever: Retriever,
        generator: Generator,
        output_filter: KeywordDetector,
        messages: dict[str, dict[str, str]],
        resources: list[dict[str, Any]],
        clock: Callable[[], float] = time.monotonic,
    ):
        self.settings = settings
        self.crisis = crisis
        self.retriever = retriever
        self.generator = generator
        self.output_filter = output_filter
        self.messages = messages
        self.resources = resources
        self.clock = clock

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> "Pipeline":
        settings = settings or load_settings()
        configure(settings.debug_logging)
        client = SunbirdClient(settings.sunbird, settings.api_key)
        keywords = KeywordDetector.from_file(settings.crisis.keywords_path)
        classifier = LLMRiskClassifier(client) if settings.crisis.use_llm_classifier else None
        return cls(
            settings=settings,
            crisis=CrisisDetector(keywords, classifier),
            retriever=TfidfRetriever.load(settings.retrieval.index_path),
            generator=Generator(
                client,
                settings.retrieval.max_answer_chars,
                reply_temperature=settings.generation.reply_temperature,
                mode=settings.generation.mode,
            ),
            output_filter=KeywordDetector.from_file(settings.crisis.unsafe_output_patterns_path),
            messages=load_messages(),
            resources=load_resources(),
        )

    def crisis_result(self, source: str) -> ChatResult:
        return ChatResult(
            reply=_bilingual(self.messages["crisis"]),
            crisis=True,
            crisis_source=source,
            resources=self.resources,
        )

    def respond(self, message: str, history: list[dict[str, str]] | None = None, mood: str | None = None) -> ChatResult:
        s = self.settings
        message = (message or "").strip()[: s.max_message_chars]
        history = [
            {"role": m["role"], "content": str(m["content"])[: s.max_message_chars * 2]}
            for m in (history or [])
            if m.get("role") in ("user", "assistant") and m.get("content")
        ][-s.max_history_messages :]
        first_turn = not any(m["role"] == "assistant" for m in history)
        deadline = self.clock() + s.request_budget_seconds
        log_text(s.debug_logging, "user message", message)

        result = self._respond(message, history, mood, first_turn, deadline)
        if first_turn:
            result.disclaimer = dict(self.messages["disclaimer"])
        logger.info(
            "reply crisis=%s source=%s fallback=%s matched=%s",
            result.crisis, result.crisis_source, result.fallback, result.retrieval_matched,
        )
        log_text(s.debug_logging, "reply", result.reply)
        return result

    def _respond(self, message, history, mood, first_turn, deadline) -> ChatResult:
        # 1. Crisis detection first.
        prev_user = next((m["content"] for m in reversed(history) if m["role"] == "user"), None)
        risk: RiskResult = self.crisis.check(message, context=prev_user, deadline=deadline)
        if risk.is_high:
            log_text(self.settings.debug_logging, "crisis reason", risk.reason)
            return self.crisis_result(risk.source)

        # 2. Translate + retrieve.
        # Short follow-ups ("can they help? how?") need the previous message for topic.
        query_text = message
        if prev_user and len(message.split()) < self.settings.retrieval.context_short_message_words:
            query_text = f"{prev_user}\n{message}"
        try:
            english = self.generator.translate_to_english(query_text, deadline=deadline)
        except SunbirdError as exc:
            logger.warning("translation failed: %s", type(exc).__name__)
            return ChatResult(reply=_bilingual(self.messages["fallback_error"]), fallback=True, resources=self.resources)
        log_text(self.settings.debug_logging, "translation", english)
        r = self.settings.retrieval
        hits = self.retriever.search(english, r.top_k)
        matched = bool(hits) and hits[0].score >= r.min_similarity

        # 3. Generate.
        try:
            if matched:
                reply = self.generator.grounded_reply(message, history, hits, mood, first_turn, deadline)
            else:
                reply = self.generator.general_reply(message, history, mood, first_turn, deadline)
        except SunbirdError as exc:
            logger.warning("generation failed: %s", type(exc).__name__)
            key = "fallback_general" if not matched else "fallback_error"
            return ChatResult(reply=_bilingual(self.messages[key]), fallback=True, retrieval_matched=matched)

        # 4. Output safety check.
        if self.output_filter.match(reply):
            logger.warning("generated reply blocked by output filter")
            return self.crisis_result("output_check")
        return ChatResult(reply=reply, retrieval_matched=matched)
