# Architecture and design decisions

## Data flow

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

## Core capabilities

- Validate integer-cent, balanced debit/credit transactions.
- Persist transaction IDs and payload hashes to distinguish retries from conflicting duplicates.
- Reconcile a settlement feed to payment records and classify matched, missing, unexpected or mismatched amounts.
- Flag large transactions and rapid repeated activity as review signals, not fraud verdicts.

## Decisions

- Keep the executable demo deterministic and local to simplify review and testing.
- Separate input validation, transformation and serving logic. Use explicit state where replay or deduplication matters.
- Use synthetic examples, never sensitive or employer-owned data.
- Store outputs in a separate generated directory so the original inputs remain unchanged.

## Scaling path (not implemented or tested)

Use Kafka partitions keyed by transaction ID, Spark Structured Streaming with checkpointing, Delta Lake or Snowflake for the durable ledger, and dbt for reconciliation models. Add formal control totals, signed inputs, access controls, reconciliation SLAs, and operational review.

## Constraints

Local replay simulates event ingestion. It is not connected to a payment processor. The example handles only USD integer cents, no FX or complex settlement windows. Rules flag activity for review; no fraud classifier is trained or validated.
