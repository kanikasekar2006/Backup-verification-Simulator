import os
from agent.agent import run_agent


def test_run_agent_with_bad_backup():
    original_file = os.path.join("validator", "test_data", "original.csv")
    backup_file = os.path.join("validator", "test_data", "backup_bad.csv")

    result = run_agent(original_file, backup_file)

    assert isinstance(result, dict)
    assert result["validation"]["status"] == "FAIL"
    assert result["validation"]["missing_rows"] == 1
    assert result["validation"]["duplicates"] == 1
    assert isinstance(result["ai_analysis"], str)
    assert "BACKUP VERIFICATION REPORT" in result["report"]
