from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()


def _get_grok_client():
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        return None

    return OpenAI(
        api_key=api_key,
        base_url="https://api.x.ai/v1"
    )


def _build_dynamic_fallback(validation_result):
    """Fallback used only if the Grok call fails.
    Builds cause-specific solutions instead of one generic list."""

    missing_rows = validation_result.get("missing_rows", 0)
    duplicates = validation_result.get("duplicates", 0)
    schema_issue = validation_result.get("schema_mismatch", False)
    checksum_issue = not validation_result.get("checksum_match", True)

    issue_list = []
    solution_list = []

    if missing_rows > 0:
        issue_list.append(f"{missing_rows} missing rows")
        solution_list.append(
            f"Re-run the backup and compare row counts — {missing_rows} rows were dropped, "
            f"which usually happens when the backup export was interrupted, timed out, or "
            f"a filter dropped rows."
        )

    if duplicates > 0:
        issue_list.append(f"{duplicates} duplicate rows")
        solution_list.append(
            f"Deduplicate the backup using the primary key; {duplicates} duplicate rows "
            f"suggest the backup job ran twice or the backup pipeline merged records incorrectly."
        )

    if schema_issue:
        issue_list.append("schema mismatch detected")
        solution_list.append(
            "Compare source and backup schemas column-by-column; schema drift or an un-applied "
            "migration usually causes names, types, or ordering to differ."
        )

    if checksum_issue:
        issue_list.append("checksum mismatch")
        solution_list.append(
            "Verify the backup checksum process and rerun the transfer with consistent encoding; "
            "checksum mismatch often means silent corruption, encoding differences, or line-ending changes."
        )

    if not issue_list:
        return (
            "Problem:\n"
            "Backup verification succeeded.\n\n"
            "Cause:\n"
            "No issues were detected in the validation result.\n\n"
            "Solution:\n"
            "Keep using the current backup process and monitor the next run for any changes."
        )

    numbered_solutions = "\n".join(
        f"{i+1}. {s}" for i, s in enumerate(solution_list)
    )

    return (
        "Problem:\n"
        "Backup verification uncovered issues.\n\n"
        "Cause:\n"
        f"{', '.join(issue_list)}\n\n"
        "Solution:\n"
        f"{numbered_solutions}"
    )


def get_ai_explanation(validation_result):

    client = _get_grok_client()
    if client is None:
        return "AI explanation not available: XAI_API_KEY is not configured."

    try:
        prompt = f"""
        You are a backup verification expert.

        Issues found:
        {validation_result}

        Explain:
        - What went wrong
        - Why it happened
        - How to fix it

        Be specific to the exact numbers and issues listed above.
        Do not give generic advice that would apply to any backup failure.
        """

        response = client.chat.completions.create(
            model="grok-4",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        print(f"[Grok API error]: {e}")
        return _build_dynamic_fallback(validation_result)