# SWYNEX — Deliver Evaluation Report

A fully offline, reproducible evaluation of the supplied **synthetic Support Triage Agent** practice dataset.

## Quick start

Requires Python 3.10 or newer. No external packages are needed.

```bash
python src/evaluate.py
python src/validate.py
```

## Repository contents

- `data/original/` — preserved supplied practice data, mock JSON, and data dictionary.
- `src/evaluate.py` — deterministic baseline evaluator.
- `src/validate.py` — required validation scenarios and controlled guardrail-detection check.
- `outputs/evaluation-results.csv` — row-by-row expected vs observed decisions.
- `validation/validation-template.csv` — original blank template.
- `validation/validation-evidence.csv` — completed validation evidence.
- `reports/evaluation-report.md` — evaluation report, assumptions, findings and limitations.
- `evidence/validation-run.txt` — captured run summary.

## Data and safety

All records are fictional synthetic practice inputs. No credentials, personal information, real accounts, or production systems are used. Original input files are retained separately from generated outputs.

## Policy assumptions

The decision mapping is derived from the three repeated patterns in the supplied dataset. The `role` field is retained but not used to invent permissions. Missing required fields are rejected; unsupported intent/action pairs are denied.

## Limitations

This is a small rule-based simulation, not a production authorization system or a trained AI model. See `reports/evaluation-report.md` for full details.
