import argparse
import csv
import json
from pathlib import Path
from .ledger import open_ledger, ingest, reconcile, risk_flags, control_totals

def main():
    p=argparse.ArgumentParser(description="LedgerPulse reconciliation demonstration")
    p.add_argument("--events",type=Path,default=Path("data/payments.jsonl"))
    p.add_argument("--statement",type=Path,default=Path("data/settlement.csv"))
    p.add_argument("--output",type=Path,default=Path("output"))
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    db=open_ledger(args.output/"ledger.db")
    with args.events.open() as source:
        counts,rejected=ingest(db,source)
    with args.statement.open(newline="") as source:
        reconciled=reconcile(db,csv.DictReader(source))
    report=dict(ingestion=counts,rejected=rejected,control_totals=control_totals(db),
                reconciliation=reconciled,review_flags=risk_flags(db))
    db.close()
    (args.output/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
