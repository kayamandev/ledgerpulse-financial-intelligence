import csv
import hashlib
import json
import sqlite3
from datetime import datetime
from pathlib import Path

def open_ledger(path: Path):
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS transactions(id TEXT PRIMARY KEY, hash TEXT NOT NULL,
        user_id TEXT NOT NULL, occurred_at TEXT NOT NULL, cents INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS postings(tx_id TEXT, account TEXT, side TEXT, cents INTEGER,
        FOREIGN KEY(tx_id) REFERENCES transactions(id));
    """)
    db.execute("PRAGMA foreign_keys=ON")
    return db

def validate(event):
    if event["currency"] != "USD" or not isinstance(event["id"], str) or not event["id"]:
        raise ValueError("invalid currency or ID")
    if not isinstance(event["user_id"], str) or not event["user_id"]:
        raise ValueError("invalid user")
    date = datetime.fromisoformat(event["occurred_at"].replace("Z", "+00:00"))
    if date.utcoffset() is None:
        raise ValueError("timestamp needs timezone")
    if not isinstance(event["postings"], list) or len(event["postings"]) < 2:
        raise ValueError("need at least two postings")
    total = {"debit": 0, "credit": 0}
    for item in event["postings"]:
        if (item["side"] not in total or not isinstance(item["account"], str) or not item["account"]
                or type(item["cents"]) is not int or not 0 < item["cents"] <= 10**12):
            raise ValueError("invalid posting")
        total[item["side"]] += item["cents"]
    if total["debit"] != total["credit"]:
        raise ValueError("unbalanced")
    return total["debit"], date.isoformat()

def ingest(db, lines):
    report = {"accepted":0,"duplicate":0,"conflict":0,"rejected":0}
    rejected = []
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            cents, date = validate(event)
            digest = hashlib.sha256(json.dumps(event, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
            report["rejected"] += 1
            rejected.append({"line":line_number,"reason":"invalid transaction"})
            continue
        with db:
            previous = db.execute("SELECT hash FROM transactions WHERE id=?", (event["id"],)).fetchone()
            if previous:
                status = "duplicate" if previous[0] == digest else "conflict"
                report[status] += 1
                if status == "conflict":
                    rejected.append({"line":line_number,"reason":"transaction ID conflict"})
                continue
            db.execute("INSERT INTO transactions VALUES (?,?,?,?,?)",
                       (event["id"],digest,event["user_id"],date,cents))
            db.executemany("INSERT INTO postings VALUES (?,?,?,?)",
                [(event["id"],x["account"],x["side"],x["cents"]) for x in event["postings"]])
            report["accepted"] += 1
    return report, rejected

def reconcile(db, rows):
    ledger = dict(db.execute("SELECT id,cents FROM transactions"))
    statement = {}
    for row in rows:
        tid, cents = row["transaction_id"], int(row["amount_cents"])
        if not tid or tid in statement or cents <= 0:
            raise ValueError("invalid or duplicate statement line")
        statement[tid] = cents
    result=[]
    for tid in sorted(set(ledger) | set(statement)):
        actual, expected = ledger.get(tid), statement.get(tid)
        status = ("unexpected_statement" if actual is None else
                  "missing_statement" if expected is None else
                  "matched" if actual == expected else "amount_mismatch")
        result.append(dict(transaction_id=tid,ledger_cents=actual,statement_cents=expected,status=status))
    return result

def risk_flags(db, large_cents=100_000, burst_seconds=60):
    groups={}
    for tid,user,when,cents in db.execute("SELECT id,user_id,occurred_at,cents FROM transactions"):
        groups.setdefault(user,[]).append((datetime.fromisoformat(when),tid,cents))
    flags=[]
    for records in groups.values():
        records.sort()
        for index,(when,tid,cents) in enumerate(records):
            if cents >= large_cents:
                flags.append(dict(transaction_id=tid,rule="large_amount"))
            if index >= 2 and (when-records[index-2][0]).total_seconds() <= burst_seconds:
                flags.append(dict(transaction_id=tid,rule="rapid_activity"))
    return sorted(flags,key=lambda x:(x["transaction_id"],x["rule"]))

def control_totals(db):
    return dict(db.execute("SELECT side, SUM(cents) FROM postings GROUP BY side"))
