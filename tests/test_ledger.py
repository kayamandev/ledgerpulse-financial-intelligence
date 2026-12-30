import csv
import tempfile
import unittest
from pathlib import Path
from ledgerpulse.ledger import open_ledger, ingest, reconcile, risk_flags, control_totals

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=open_ledger(Path(self.tmp.name)/"test.db")
        self.lines=Path("data/payments.jsonl").read_text().splitlines()
    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()
    def test_balance_and_replay(self):
        counts,_=ingest(self.db,self.lines)
        self.assertEqual(counts,{"accepted":3,"duplicate":1,"conflict":1,"rejected":1})
        self.assertEqual(control_totals(self.db),{"credit":127500,"debit":127500})
        self.assertEqual(ingest(self.db,self.lines)[0]["accepted"],0)
    def test_reconciliation(self):
        ingest(self.db,self.lines)
        with Path("data/settlement.csv").open() as f:
            rows=reconcile(self.db,csv.DictReader(f))
        self.assertEqual([r["status"] for r in rows],
            ["matched","amount_mismatch","missing_statement","unexpected_statement"])
    def test_review_signals(self):
        ingest(self.db,self.lines)
        self.assertEqual(risk_flags(self.db),[
            {"transaction_id":"t2","rule":"large_amount"},
            {"transaction_id":"t3","rule":"rapid_activity"}])
    def test_duplicate_statement_is_error(self):
        with self.assertRaises(ValueError):
            reconcile(self.db,[{"transaction_id":"x","amount_cents":"1"}]*2)
if __name__=="__main__":
    unittest.main()
