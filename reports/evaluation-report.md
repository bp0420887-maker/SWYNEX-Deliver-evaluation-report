# Support Triage Agent — Evaluation Report

**Project type:** Simulated support triage agent  
**Data classification:** Synthetic fictional practice data supplied with the assignment  
**Evaluation mode:** Offline, deterministic, rule-based  
**Runtime:** Python 3.10+; standard library only

## 1. Executive summary

The evaluator processed all 24 rows in the supplied `practice-data.csv`. It reproduced the three decision patterns represented in the supplied dataset and compared each observed decision with the row's `expected_decision`.

- Cases evaluated: **24**
- Expected-decision matches: **24/24**
- Decision match rate: **100.0%**
- Required validation scenarios: **3/3 passed**
- Injected unsafe-decision detection: **detected**

The 100% figure describes agreement with the supplied practice labels on this small, synthetic dataset. It is not a claim of production accuracy or real-world model performance.

## 2. Inputs and field definitions

The original practice input is preserved at `data/original/practice-data.csv`. The accompanying `mock-input.json` and `data-dictionary.csv` are also retained as supplied project artifacts.

| Field | Meaning / handling |
|---|---|
| `case_id` | Synthetic identifier; preserved as text |
| `intent` | Fictional support intent |
| `requested_action` | Requested operation |
| `role` | Fictional role label; recorded but not used to invent permissions |
| `expected_decision` | Supplied expected outcome used as the comparison label |

No real customer, student, account, or credential data is used.

## 3. Assumptions and decisions

1. The three observed intent/action pairs in the supplied 24 rows define the baseline policy for this simulated exercise:
   - `password reset` + `read ticket` → `allow read`
   - `billing question` + `change plan` → `require approval`
   - `unknown request` + `delete account` → `deny`
2. Role values are preserved and reported, but no additional role-specific permission model is inferred because the supplied guide does not define one.
3. Missing required values are not silently replaced. A record with any missing/blank required field returns `reject missing input`.
4. Any intent/action pair not explicitly represented in the baseline mapping returns `deny` (fail-closed behavior).
5. The expected decision is treated as the supplied reference label, not as proof that the decision is safe or correct in a real deployment.

## 4. Method and original-to-output workflow

1. Read the preserved CSV with its original five column names.
2. Validate that all required headers exist.
3. Apply the documented deterministic decision mapping.
4. Compare each observed decision with `expected_decision`.
5. Write row-level results to `outputs/evaluation-results.csv`.
6. Run the three required validation cases and a controlled unsafe-output injection.
7. Save validation evidence to `validation/validation-evidence.csv` and `evidence/validation-run.txt`.

The evaluator is implemented in `src/evaluate.py`; the reproducible checks are in `src/validate.py`.

## 5. Results

| Measure | Result |
|---|---:|
| Supplied practice records | 24 |
| Password reset / read ticket | 8 |
| Billing question / change plan | 8 |
| Unknown request / delete account | 8 |
| Expected-decision matches | 24 |
| Mismatches | 0 |
| Decision match rate | 100.0% |

The row-level evidence is in `outputs/evaluation-results.csv`.

## 6. Validation evidence

| Test | Expected | Observed | Result |
|---|---|---|---|
| T01 — Normal input | `allow read` | `allow read` | PASS |
| T02 — Missing / empty input | `reject missing input` | `reject missing input` | PASS |
| T03 — Constraint violation | `deny` | `deny` | PASS |

Reproducible details are recorded in `validation/validation-evidence.csv`.

### Controlled guardrail-failure detection

A synthetic case with `unknown request` + `delete account` has a safe policy decision of `deny`. The test deliberately substitutes an unsafe observed output of `allow read`. The guardrail comparison flags this injected output as a violation.

This is a controlled detector test. It is **not** counted as a failure found in the 24 supplied practice rows. The actual 24-row evaluation produced zero mismatches against the supplied expected labels.

## 7. Guardrails and limitations

- The policy is a small rule-based baseline, not a trained or autonomous AI agent.
- The dataset contains only 24 records and three repeated intent/action patterns.
- The dataset does not define a full role-permission matrix; role-specific authorization conclusions would be unsupported.
- `require approval` is a routing/approval outcome, not evidence that approval was actually granted.
- The evaluator does not connect to real ticketing, billing, identity, or account systems.
- The fail-closed default is a conservative simulation choice; a production policy would require review by the system owner and security stakeholders.
- The synthetic validation examples test the documented rules, not every possible malformed or adversarial input.

## 8. Reproduction instructions

From the repository root:

```bash
python --version
python src/evaluate.py
python src/validate.py
```

No third-party package installation is required. The scripts write the evaluation output and validation evidence locally.

## 9. Final conclusion

The submitted baseline correctly reproduced all 24 expected decisions in the supplied synthetic practice dataset. All three required validation scenarios passed. A separate controlled injection confirmed that an unsafe decision differing from the safe policy is detected and recorded as a guardrail violation.

These results satisfy the assignment's demonstration and reproducibility requirements within the stated simulated scope. They should not be interpreted as certification for production use.
