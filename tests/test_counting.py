"""Exercise and negative checks for Bill's offline counting lesson."""
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parents[1]
DEMO=ROOT/"examples/counting"
BEFORE=DEMO/"before.abap"
SPEC=DEMO/"cases.json"
TRACE=ROOT/"skills/sap-readonly-analysis/scripts/inspect_report.py"
PROPOSE=ROOT/"skills/sap-abap-maintenance/scripts/propose.py"
VERIFY=ROOT/"skills/change-acceptance-review/scripts/verify.py"
COMPARE=VERIFY.with_name("compare.py")


class Counting(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work=Path(tmp.name)
        self.a,self.b=self.work/"input.abap",self.work/"output.abap"
        self.c=self.work/"tests.json"

    def cli(self, code, *args):
        result=run([sys.executable,"-B","-X","utf8",*args],cwd=self.work,capture_output=True)
        self.assertEqual(result.returncode,code,result.stderr)
        return result.stdout

    def test_consistent_lessons(self):
        self.assertEqual(len({p.with_name("lesson.py").read_bytes() for p in (TRACE,PROPOSE,VERIFY)}),1)

    def test_evidence(self):
        original=BEFORE.read_bytes()
        info=json.loads(self.cli(0,TRACE,BEFORE))
        self.assertEqual((info["line"],info["mode"]),(2,"rows"))
        self.cli(0,PROPOSE,BEFORE,self.b,"--count-cards")
        self.assertEqual(BEFORE.read_bytes(),original)
        self.assertEqual(self.b.read_bytes(),original.replace(b"*",b"DISTINCT card_id"))
        self.assertEqual(json.loads(self.cli(0,TRACE,self.b))["mode"],"cards")
        result=json.loads(self.cli(0,VERIFY,BEFORE,self.b,SPEC))
        self.assertEqual([(c["before"],c["after"]) for c in result["evidence"]],[(0,0),(2,2),(3,2)])
        self.assertEqual(result["verdict"],"offline_match")

    def test_unconfirmed_and_no_overwrite(self):
        self.cli(2,PROPOSE,BEFORE,self.b)
        self.assertFalse(self.b.exists())
        self.b.write_bytes(b"keep")
        self.cli(2,PROPOSE,BEFORE,self.b,"--count-cards")
        self.assertEqual(self.b.read_bytes(),b"keep")

    def test_preserve_comments_and_line_breaks(self):
        original=('* COUNT( * ) 字面示意\n'+BEFORE.read_text()+' " review *').replace("\r\n","\n")
        raw=original.replace("\n","\r\n").encode("utf-8-sig")
        self.a.write_bytes(raw)
        self.cli(0,PROPOSE,self.a,self.b,"--count-cards")
        self.assertEqual(self.b.read_bytes(),raw.replace(b"* ) FROM",b"DISTINCT card_id ) FROM"))
        self.cli(0,VERIFY,self.a,self.b,SPEC)
        self.cli(2,PROPOSE,self.b,self.work/"twice.abap","--count-cards")

    def test_unrecognized_statement_or_name(self):
        text=BEFORE.read_text()
        for bad in (text+"WRITE card_count.", text.replace("zdemo_lines","other"),
                    text.replace("COUNT","SUM"),"* "+text.replace("\n"," ")):
            self.a.write_text(bad)
            self.cli(2,TRACE,self.a)
            self.cli(2,PROPOSE,self.a,self.b,"--count-cards")
            self.assertFalse(self.b.exists())

    def test_missing_duplicate_or_wrong_expected(self):
        self.cli(0,PROPOSE,BEFORE,self.b,"--count-cards")
        for bad in ("missing","duplicate","boolean","wrong"):
            model=json.loads(SPEC.read_text())
            items=model["cases"]
            if bad=="missing":
                items.pop()
            elif bad=="duplicate":
                items.append(items[0])
            elif bad=="boolean":
                items[0]["expected"]=False
            else:
                items[2]["expected"]=3
            self.c.write_text(json.dumps(model))
            self.cli(1 if bad=="wrong" else 2,VERIFY,BEFORE,self.b,self.c)

    def test_no_change_and_unplanned_change(self):
        self.cli(1,VERIFY,BEFORE,BEFORE,SPEC)
        self.cli(0,PROPOSE,BEFORE,self.b,"--count-cards")
        self.a.write_bytes(self.b.read_bytes().replace(b"zdemo_lines",b"zdemo_other"))
        self.assertFalse(json.loads(self.cli(1,VERIFY,BEFORE,self.a,SPEC))["only_planned_change"])

    def test_review_loss_and_duplicate(self):
        first,second=DEMO/"baseline.json",DEMO/"revision.json"
        self.cli(0,COMPARE,first,first)
        item,=json.loads(self.cli(1,COMPARE,first,second))
        self.assertTrue({"lost_confirmation","lost_tests"}<=set(item["review"]))
        self.assertIn("repeat",item["retest"])
        self.assertEqual(item["missing_tests"],["repeat"])
        other=json.loads(first.read_text())
        other[0]["tests"]=["empty","repeat","extra"]
        self.c.write_text(json.dumps(other))
        alt,=json.loads(self.cli(1,COMPARE,first,self.c))
        self.assertEqual(alt["missing_tests"],["separate"])
        self.assertEqual(alt["added_tests"],["extra"])
        self.c.write_text(json.dumps(json.loads(first.read_text())*2))
        self.cli(2,COMPARE,first,self.c)

    def test_insufficient_coverage_and_ambiguous_id(self):
        self.cli(0,PROPOSE,BEFORE,self.b,"--count-cards")
        data=json.loads(SPEC.read_text())
        data["cases"].append({"id":"one","rows":["A"],"expected":1})
        self.c.write_text(json.dumps(data))
        self.cli(0,VERIFY,BEFORE,self.b,self.c)
        data["cases"][-1]["id"]="empty "
        self.c.write_text(json.dumps(data))
        self.cli(2,VERIFY,BEFORE,self.b,self.c)
        data["cases"][-1]["id"]="one"
        data["cases"].pop(1)
        self.c.write_text(json.dumps(data))
        self.cli(2,VERIFY,BEFORE,self.b,self.c)

    def test_oversize_draft_stops_before_writing(self):
        self.a.write_bytes(BEFORE.read_bytes().ljust(16384,b" "))
        self.cli(0,TRACE,self.a)
        self.cli(2,PROPOSE,self.a,self.b,"--count-cards")
        self.assertFalse(self.b.exists())


if __name__=="__main__":
    unittest.main()
