import pydantic
import pytest

from src.agent.schemas import TriageResult


def test_triage_schema_valid():
    result = TriageResult(intent="refund", language="en", confidence=0.95, needs_human=False)
    assert result.intent == "refund"
    assert result.language == "en"
    assert result.confidence == 0.95
    assert result.needs_human is False

def test_wrong_intent_in_triage_schema():
    with pytest.raises(pydantic.ValidationError):
        TriageResult(intent="cancel", language="en", confidence=0.95, needs_human=False)

def test_over_confidence_in_triage_schema():
    with pytest.raises(pydantic.ValidationError):
        TriageResult(intent="refund", language="en", confidence=1.5, needs_human=False)

def test_string_confidence_in_triage_schema():
    with pytest.raises(pydantic.ValidationError):
        TriageResult(intent="refund", language="en", confidence="0.8", needs_human=False)

def test_missing_data_in_triage_schema():
    with pytest.raises(pydantic.ValidationError):
        TriageResult(intent="refund", language="en", confidence=0.95)