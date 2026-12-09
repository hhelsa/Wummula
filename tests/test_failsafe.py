import pytest

from wummula.crisis import LLMRiskClassifier
from wummula.sunbird_client import SunbirdError, SunbirdHTTPError, SunbirdResponseError, SunbirdTimeout
from tests.conftest import FakeClient


@pytest.mark.parametrize("exc", [SunbirdTimeout("t"), SunbirdHTTPError(500, "x"), SunbirdResponseError("x"), SunbirdError("x")])
def test_classifier_api_errors_are_failsafe_high(exc):
    result = LLMRiskClassifier(FakeClient(classify=exc)).classify("Ndi bubi")
    assert result.is_high and result.source == "failsafe"


def test_pipeline_shows_resources_when_classifier_api_fails(make_pipeline):
    pipeline, client = make_pipeline(FakeClient(classify=SunbirdTimeout("t")))
    result = pipeline.respond("Ndi bubi nnyo leero")
    assert result.crisis and result.crisis_source == "failsafe"
    assert result.resources
    assert client.calls == ["classify"]  # no translation/generation after fail-safe


def test_translation_failure_gives_friendly_fallback_with_resources(make_pipeline):
    pipeline, _ = make_pipeline(FakeClient(translate=SunbirdTimeout("t")))
    result = pipeline.respond("Sisobola kwebaka")
    assert result.fallback and not result.crisis and result.resources
