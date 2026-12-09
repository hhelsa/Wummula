import pytest

from wummula.crisis import ClassifierParseError, LLMRiskClassifier, parse_classifier_output
from tests.conftest import FakeClient


def test_parse_valid():
    assert parse_classifier_output('{"risk": "high", "reason": "mentions dying"}') == ("high", "mentions dying")
    assert parse_classifier_output('```json\n{"risk": "low", "reason": "stress"}\n```') == ("low", "stress")


@pytest.mark.parametrize("raw", [
    "",
    "high",
    "Sure! {\"risk\": \"low\", \"reason\": \"x\"}",          # extra prose
    '{"risk": "low", "reason": "x"} thanks',                  # trailing text
    '{"risk": "medium", "reason": "x"}',                      # invalid value
    '{"risk": "HIGH", "reason": "x"}',                        # strict casing
    '{"risk": "low"}',                                        # missing key
    '{"risk": "low", "reason": "x", "extra": 1}',             # extra key
    '{"risk": "low", "reason": 5}',                           # wrong type
    '["high"]',                                               # not an object
    '{"risk": "low", "reason": "x"',                          # truncated
])
def test_parse_malformed_raises(raw):
    with pytest.raises(ClassifierParseError):
        parse_classifier_output(raw)


@pytest.mark.parametrize("raw", ["not json", '{"risk": "maybe", "reason": ""}', ""])
def test_classifier_malformed_output_is_failsafe_high(raw):
    result = LLMRiskClassifier(FakeClient(classify=raw)).classify("Ndi bubi")
    assert result.risk == "high" and result.source == "failsafe"


def test_classifier_low_passes_through():
    result = LLMRiskClassifier(FakeClient()).classify("Ndi bulungi")
    assert result.risk == "low" and result.source == "classifier"
