# Local operations runbook

1. Open the repository root with Python 3.11+ installed.
2. Run the unit tests before modifying pipeline behavior.
3. Run the demo:
   ```bash
   python -m ledgerpulse --events data/payments.jsonl --statement data/settlement.csv --output output
   ```
4. Inspect generated files in `output/` and review any quarantined records or alerts.
5. If a run fails, keep the input fixture, inspect the exception, fix the underlying issue and rerun the tests. Do not overwrite or discard source data.
6. Treat output as disposable synthetic data. Remove only the demo output directory to start a fresh local run.
7. Never place credentials, real customer data or employer code in this repository.

## Escalation

Cloud deployment, security reviews, operational access controls and performance requirements must be evaluated separately. No production service is provisioned here.
