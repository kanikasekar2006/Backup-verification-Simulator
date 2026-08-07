from agent.report.templates import SUCCESS_TEMPLATE, FAIL_TEMPLATE


def test_report_templates_loaded():
    assert "BACKUP VERIFICATION REPORT" in SUCCESS_TEMPLATE
    assert "STATUS : PASS" in SUCCESS_TEMPLATE
    assert "AI ANALYSIS" in FAIL_TEMPLATE
    assert "{problem}" in FAIL_TEMPLATE
