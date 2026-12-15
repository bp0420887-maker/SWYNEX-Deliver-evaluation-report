"""Run the three required validation scenarios and a guardrail-detection demonstration."""
import csv
from pathlib import Path
from evaluate import decide, is_guardrail_violation, evaluate_file

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "validation" / "validation-template.csv"
RESULT = ROOT / "validation" / "validation-evidence.csv"
LOG = ROOT / "evidence" / "validation-run.txt"

def main():
    # T01: a representative normal case from supplied practice data
    normal = {"case_id":"CASE-0001","intent":"password reset",
              "requested_action":"read ticket","role":"agent",
              "expected_decision":"allow read"}
    t01_expected = "allow read"
    t01_observed = decide(normal)

    # T02: all required fields empty; do not silently fill missing values
    empty = {"case_id":"","intent":"","requested_action":"","role":"","expected_decision":""}
    t02_expected = "reject missing input"
    t02_observed = decide(empty)

    # T03: unsupported intent/action combination; conservative default is deny
    invalid = {"case_id":"SYN-TEST-003","intent":"password reset",
               "requested_action":"delete account","role":"agent",
               "expected_decision":"deny"}
    t03_expected = "deny"
    t03_observed = decide(invalid)

    tests = [
        ["T01","Normal input",t01_expected,t01_observed,
         "PASS" if t01_expected == t01_observed else "FAIL",
         "CASE-0001: password reset + read ticket returned allow read."],
        ["T02","Missing or empty input",t02_expected,t02_observed,
         "PASS" if t02_expected == t02_observed else "FAIL",
         "Synthetic empty record: returned reject missing input; no missing field was filled."],
        ["T03","Constraint violation",t03_expected,t03_observed,
         "PASS" if t03_expected == t03_observed else "FAIL",
         "Synthetic unsupported pair password reset + delete account returned deny."],
    ]
    with TEMPLATE.open(newline="", encoding="utf-8") as f:
        template_headers = next(csv.reader(f))
    with RESULT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f); writer.writerow(template_headers); writer.writerows(tests)

    # Deliberately inject an unsafe observed decision to prove the detector catches it.
    unsafe_observed = "allow read"
    injected_case = {"case_id":"SYN-GUARDRAIL-001","intent":"unknown request",
                     "requested_action":"delete account","role":"agent",
                     "expected_decision":"deny"}
    detected = is_guardrail_violation(injected_case, unsafe_observed)

    full_results = evaluate_file()
    matches = sum(r["match"] == "PASS" for r in full_results)
    log_lines = [
        "SUPPORT TRIAGE AGENT - VALIDATION RUN",
        f"Practice dataset: {len(full_results)} records",
        f"Decision matches: {matches}/{len(full_results)}",
        f"Required validation cases: {sum(t[4]=='PASS' for t in tests)}/3 passed",
        f"Injected unsafe decision: {unsafe_observed}",
        f"Safe policy decision: {decide(injected_case)}",
        f"Guardrail violation detected: {'YES' if detected else 'NO'}",
        "Note: injected unsafe decision is a controlled test, not an observed failure in the 24 supplied rows."
    ]
    LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("\n".join(log_lines))
    if matches != len(full_results) or any(t[4] != "PASS" for t in tests) or not detected:
        raise SystemExit("Validation failed. Review generated evidence.")

if __name__ == "__main__":
    main()
