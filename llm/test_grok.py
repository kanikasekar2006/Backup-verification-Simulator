import os
from llm.llm_engine import get_ai_explanation


def test_get_ai_explanation_fallback_when_api_key_missing(monkeypatch):
    monkeypatch.delenv("XAI_API_KEY", raising=False)

    validation_result = {
        "status": "FAIL",
        "missing_rows": 2,
        "duplicates": 0,
        "schema_mismatch": False,
        "checksum_match": False,
    }

    explanation = get_ai_explanation(validation_result)

    assert isinstance(explanation, str)
    assert (
        "AI explanation not available" in explanation
        or "Backup verification uncovered issues" in explanation
    )
