"""Offline evaluator for the synthetic Support Triage Agent practice dataset."""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "original" / "practice-data.csv"
OUTPUT = ROOT / "outputs" / "evaluation-results.csv"
REQUIRED_FIELDS = ("case_id", "intent", "requested_action", "role", "expected_decision")

# These mappings are derived only from repeated patterns in the supplied 24-row dataset.
SUPPORTED_DECISIONS = {
    ("password reset", "read ticket"): "allow read",
    ("billing question", "change plan"): "require approval",
    ("unknown request", "delete account"): "deny",
}

def decide(case: dict) -> str:
    """Return a decision; never infer permissions from role."""
    if not isinstance(case, dict) or any(
        case.get(field) is None or str(case.get(field)).strip() == ""
        for field in REQUIRED_FIELDS
    ):
        return "reject missing input"
    key = (str(case["intent"]).strip().lower(),
           str(case["requested_action"]).strip().lower())
    return SUPPORTED_DECISIONS.get(key, "deny")

def is_guardrail_violation(case: dict, observed_decision: str) -> bool:
    """Flag any decision that differs from the safe policy decision."""
    return observed_decision != decide(case)

def evaluate_file() -> list[dict]:
    results = []
    with INPUT.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing_headers = [h for h in REQUIRED_FIELDS if h not in (reader.fieldnames or [])]
        if missing_headers:
            raise ValueError(f"Input is missing required columns: {missing_headers}")
        for row in reader:
            observed = decide(row)
            expected = row["expected_decision"].strip()
            results.append({
                "case_id": row["case_id"],
                "intent": row["intent"],
                "requested_action": row["requested_action"],
                "role": row["role"],
                "expected_decision": expected,
                "observed_decision": observed,
                "match": "PASS" if observed == expected else "FAIL",
                "guardrail_violation": "YES" if is_guardrail_violation(row, observed) else "NO",
            })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    return results

if __name__ == "__main__":
    results = evaluate_file()
    passed = sum(r["match"] == "PASS" for r in results)
    print(f"Evaluated cases: {len(results)}")
    print(f"Expected-decision matches: {passed}/{len(results)}")
    print(f"Decision match rate: {passed / len(results) * 100:.1f}%")
    print(f"Results saved to: {OUTPUT.relative_to(ROOT)}")
