# LedgerPulse | Financial Intelligence

A replayable transaction journal that checks double-entry balance, reconciles settlement statements, and flags deterministic anomalies.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Local demo](https://img.shields.io/badge/demo-local-238636)
![Data](https://img.shields.io/badge/data-synthetic-blue)

An independent, AI-assisted engineering portfolio project. It uses synthetic data only and is not a production deployment or a former employer's code.

## What it demonstrates

- Validate integer-cent, balanced debit/credit transactions.
- Persist transaction IDs and payload hashes to distinguish retries from conflicting duplicates.
- Reconcile a settlement feed to payment records and classify matched, missing, unexpected or mismatched amounts.
- Flag large transactions and rapid repeated activity as review signals, not fraud verdicts.

## Architecture

```mermaid
flowchart LR
    A[Payment events] --> B[Validation]
    B --> C[SQLite journal]
    B --> Q[Rejected events]
    D[Settlement statement] --> E[Reconciler]
    C --> E
    C --> F[Risk rules]
    E --> G[Audit report]
    F --> G
```

## Run it locally

Requires Python 3.11 or newer. No credentials, paid cloud services or third-party packages are required.

```bash
python -m ledgerpulse --events data/payments.jsonl --statement data/settlement.csv --output output
```

Windows users can substitute `py -3` for `python`. Commands run from the repository root. Generated files are written to `output/` by default and ignored by Git.

## Verify

```bash
python -m unittest discover -s tests -v
python -m compileall -q ledgerpulse
```

The included CI workflow is configured to test Python 3.11 and 3.12 on Ubuntu. It has not run on GitHub yet. The included container is an optional packaging path; it has not been built or deployed in this workspace.

## Optional container usage

```bash
docker build -t local-portfolio-demo .
docker run --rm local-portfolio-demo
```

The container writes outputs inside its own filesystem and prints the report. Use the Python commands above if you want to inspect the generated local files.

## Directory guide

| Path | Purpose |
| --- | --- |
| `ledgerpulse/` | Application source and entry point |
| `tests/` | Automated regression tests |
| `data/` | Synthetic example inputs |
| `docs/` | Architecture, trade-offs and runbook |
| `.github/workflows/ci.yml` | GitHub Actions checks |
| `Dockerfile` | Local container packaging |

## Scope and limitations

Local replay simulates event ingestion. It is not connected to a payment processor. The example handles only USD integer cents, no FX or complex settlement windows. Rules flag activity for review; no fraud classifier is trained or validated.

## Enterprise extension (design only)

Use Kafka partitions keyed by transaction ID, Spark Structured Streaming with checkpointing, Delta Lake or Snowflake for the durable ledger, and dbt for reconciliation models. Add formal control totals, signed inputs, access controls, reconciliation SLAs, and operational review.

See [architecture notes](docs/architecture.md) and [operations runbook](docs/runbook.md) before adapting the demo to other environments.

## Data contract and example output

See [data contract](docs/data-contract.md) and [example report](docs/example-report.json) for the synthetic input schema and a verified local run.
