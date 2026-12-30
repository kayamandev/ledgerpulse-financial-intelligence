# Input and output contract

- JSON Lines payment fields: id, user_id, currency (USD), occurred_at (timezone-aware ISO 8601), and postings (account, side, cents). Cents must be positive integers; each event has equal total debit and credit.
- Statement CSV: transaction_id, amount_cents. One row per ID. The reconciliation classifies four outcomes without mutating the journal.
- Risk rules use a configurable large-amount threshold and a third transaction inside a 60-second window for the same synthetic user.
- Same ID and same canonical payload is a retry; same ID and differing payload is rejected.
