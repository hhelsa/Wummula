"""Shared fixtures. The Sunbird API is always mocked: no real API calls in tests."""
from __future__ import annotations

from pathlib import Path

import pytest

from wummula.config import ROOT, CrisisSettings, RetrievalSettings, Settings, SunbirdSettings, load_messages
from wummula.crisis import CrisisDetector, KeywordDetector, LLMRiskClassifier
from wummula.generator import Generator
from wummula.pipeline import Pipeline
from wummula.retrieval import TfidfRetriever, build_index, load_qa_dataset
from wummula.sunbird_client import SunbirdError

FIXTURES = Path(__file__).parent / "fixtures"
COLUMNS = {"id": "questionID", "question": ["questionTitle", "questionText"], "answer": "answerText", "rank_by": "upvotes"}


class FakeClient:
    """Stands in for SunbirdClient. `responses` maps a call kind to a value or exception."""

    def __init__(self, classify='{"risk": "low", "reason": "ok"}', translate="I cannot sleep at night",
                 reply="Ekirungi okwebaka obulungi."):
        self.responses = {"classify": classify, "translate": translate, "reply": reply}
        self.calls: list[str] = []

    def chat(self, messages, **kwargs):
        system = messages[0]["content"]
        kind = "classify" if "safety classifier" in system else "translate" if "Translate" in system else "reply"
        self.calls.append(kind)
        value = self.responses[kind]
        if isinstance(value, Exception):
            raise value
        return value


@pytest.fixture
def pairs():
    return load_qa_dataset(FIXTURES / "qa_small.csv", COLUMNS)


@pytest.fixture
def retriever(pairs):
    return TfidfRetriever(build_index(pairs))


@pytest.fixture
def settings(tmp_path):
    return Settings(
        sunbird=SunbirdSettings(base_url="https://example.test", chat_path="/tasks/chat/completions", model="sunflower-14b"),
        retrieval=RetrievalSettings(dataset_path=FIXTURES / "qa_small.csv", index_path=tmp_path / "i.json",
                                    columns=COLUMNS, top_k=3, min_similarity=0.15),
        crisis=CrisisSettings(keywords_path=ROOT / "data/crisis_keywords.txt",
                              unsafe_output_patterns_path=ROOT / "data/unsafe_output_patterns.txt"),
        api_key="test-key",
    )


@pytest.fixture
def make_pipeline(settings, retriever):
    def _make(client=None):
        client = client or FakeClient()
        return Pipeline(
            settings=settings,
            crisis=CrisisDetector(KeywordDetector.from_file(settings.crisis.keywords_path), LLMRiskClassifier(client)),
            retriever=retriever,
            generator=Generator(client, mode="direct"),
            output_filter=KeywordDetector.from_file(settings.crisis.unsafe_output_patterns_path),
            messages=load_messages(),
            resources=[{"id": "x", "name_lg": "PLACEHOLDER", "name_en": "PLACEHOLDER", "phone": "PLACEHOLDER", "verified": False}],
        ), client
    return _make


__all__ = ["FakeClient", "SunbirdError"]
