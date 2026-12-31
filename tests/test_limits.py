"""Local regression tests for the three fictional quantity-rule exercises."""
import json
from pathlib import Path
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT/"examples/limits"
FIRST = FIX/"first.json"
FULL = FIX/"confirmed.json"
ASK = ROOT/"skills/sap-interview-guide/scripts/guide.py"
SPEC = ROOT/"skills/sap-fs-design-agent/scripts/spec.py"
PLAN = ROOT/"skills/sap-test-management/scripts/plan.py"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


class WorkshopLimits(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root/"lesson.json"
        self.fs = self.root/"fs.json"
        self.cases = self.root/"plan.json"

    def save(self, path, obj):
        path.write_text(json.dumps(obj,ensure_ascii=False), encoding="utf8")
        return path

    def call(self, rc, *args):
        result = run([sys.executable,"-B","-X","utf8",*args],cwd=self.root,capture_output=True)
        self.assertEqual(result.returncode,rc,result.stderr.decode("utf8","replace"))
        if result.stdout:
            return json.loads(result.stdout.decode("utf8"))

    def test_first_conversation(self):
        answer = self.call(0,ASK,FIRST)
        self.assertEqual(answer["next"],"ask_again")
        self.assertEqual(set(answer["recorded"]),{"actor","action","unit"})
        self.assertEqual([q["field"] for q in answer["questions"]],
                         ["minimum","maximum","inside","outside","invalid"])
        self.assertNotIn("3",json.dumps(answer["questions"],ensure_ascii=False))
        self.call(2,SPEC,FIRST,"--out",self.fs)
        self.assertFalse(self.fs.exists())

    def test_no_notes_no_invented_facts(self):
        record = read(FIRST)
        record["notes"] = []
        answer = self.call(0,ASK,self.save(self.source,record))
        self.assertEqual(answer["recorded"],{})
        self.assertEqual(len(answer["questions"]),8)

    def test_unconfirmed_or_conflicting(self):
        record = read(FULL)
        record["notes"][1]["confirmed"] = False
        guide = self.call(0,ASK,self.save(self.source,record))
        self.assertEqual([q["reason"] for q in guide["questions"]],["待确认","待确认"])
        self.call(2,SPEC,self.source)
        record["notes"][1]["confirmed"] = True
        record["notes"].append({"id":"S6","quote":"最多 4 张。","confirmed":True,
                                "answers":{"maximum":4}})
        conflict, = self.call(0,ASK,self.save(self.source,record))["questions"]
        self.assertEqual(conflict["reason"],"说法不一致")
        self.assertEqual(conflict["check_notes"],["S2","S6"])
        self.call(2,SPEC,self.source)

    def test_untrusted_inputs(self):
        for change in ("dup","boolean","quote","range","negative","unknown","empty"):
            record = read(FULL)
            item = record["notes"][1]
            if change=="dup":
                item["id"] = "S1"
            if change=="boolean":
                item["answers"]["minimum"] = True
            if change=="quote":
                item["quote"] = "最少 1 张，最多 13 张。"
            if change=="range":
                item["answers"] = {"minimum":3,"maximum":1}
            if change=="negative":
                item["quote"] = "最少 1 张，最多 -3 张。"
            if change=="unknown":
                item["answers"]["other"] = "额外问题"
            if change=="empty":
                item["quote"] = ""
            self.call(2,SPEC,self.save(self.source,record),"--out",self.fs)
            self.assertFalse(self.fs.exists())
        self.source.write_text('{"id":"R1","id":"R2"}',encoding="utf8")
        self.call(2,ASK,self.source)

    def test_whole_numbers_only(self):
        data = read(FULL)
        note = data["notes"][1]
        for quote, high in [("最少 1 张，最多 1,234 张。",234), ("最少 1 张，最多 1e3 张。",3),
                            ("最少 1 张，最多 －3 张。",3), ("最少 1 张，最多 2.3 张。",3),
                            ("最少 1 张，最多 3.5 张。",3), ("最少 1 张，最多 1,23 张。",23)]:
            note.update(quote=quote,answers={"minimum":1,"maximum":high})
            self.call(2,SPEC,self.save(self.source,data))
        for quote, high in [("最少 1 张，最多 1,234 张。",1234), ("1-3 张，含两端。",3),
                            ("Minimum 1, maximum 3.",3), ("最少 １ 张，最多 ３ 张。",3)]:
            note.update(quote=quote,answers={"minimum":1,"maximum":high})
            spec = self.call(0,SPEC,self.save(self.source,data))
            self.assertEqual(spec["quantity"]["maximum"],high)

    def test_specification_and_sources(self):
        before = FULL.read_bytes()
        self.call(0,SPEC,FULL,"--out",self.fs)
        self.assertEqual(FULL.read_bytes(),before)
        draft = read(self.fs)
        self.assertEqual(draft["sources"]["invalid"],["S5"])
        self.assertEqual(draft["quantity"]["maximum"],3)
        self.assertIs(draft["quantity"]["inclusive"],True)
        self.assertEqual(self.call(0,SPEC,FULL,"--review",self.fs)["result"],"fields_match")
        del draft["outcomes"]["invalid"]
        draft["quantity"]["maximum"] = 4
        draft["quantity"]["minimum"] = True
        self.save(self.fs,draft)
        findings = self.call(1,SPEC,FULL,"--review",self.fs)
        self.assertTrue({"outcomes.invalid","quantity.maximum","quantity.minimum"} <= set(findings["fields"]))
        self.call(1,PLAN,FULL,self.fs,"--out",self.cases)
        self.assertFalse(self.cases.exists())

    def test_plan_values_from_independent_expectation(self):
        self.call(0,SPEC,FULL,"--out",self.fs)
        result = self.call(0,PLAN,FULL,self.fs)
        self.assertEqual([r["input"] for r in result["cases"]],[0,1,2,3,4,None,1.5,"abc"])
        self.assertEqual([r["expected"] for r in result["cases"]],
                         ["提示张数超出范围"]+["显示已接收"]*3+["提示张数超出范围"]+["提示请填整数"]*3)
        self.assertTrue(all(r["state"]=="not_run" for r in result["cases"]))
        self.assertEqual(set(result["cases"][3]["sources"]),{"S1","S2","S3"})

    def test_review_detects_exact_case_and_stale_results(self):
        self.call(0,PLAN,FULL,"--draft-out",self.fs)
        self.call(0,PLAN,FULL,self.fs,"--out",self.cases)
        data = read(self.cases)
        data["cases"].reverse()
        clean = self.call(0,PLAN,FULL,self.fs,"--review",self.save(self.cases,data))
        self.assertIs(clean["executed"],False)
        data["revision"] = "V1"
        data["cases"] = [r for r in data["cases"] if r["id"]!="R1-upper"]
        data["cases"][0]["state"] = "passed"
        data["cases"][0]["expected"] = "old expectation"
        changed = self.call(1,PLAN,FULL,self.fs,"--review",self.save(self.cases,data))
        self.assertEqual(set(changed["changes"]),
                         {"revision","missing:R1-upper","R1-text.state","R1-text.expected"})
        data["cases"].append(data["cases"][0])
        self.call(2,PLAN,FULL,self.fs,"--review",self.save(self.cases,data))

    def test_single_allowed_value_and_adjacent_bounds(self):
        for high,expected in [(2,[1,2,3]),(3,[1,2,3,4])]:
            data = read(FULL)
            data["notes"][1].update(quote=f"最少 2 张，最多 {high} 张。",
                                    answers={"minimum":2,"maximum":high})
            self.save(self.source,data)
            spec = self.call(0,SPEC,self.source)
            plan = self.call(0,PLAN,self.source,self.save(self.fs,spec))
            cases = plan["cases"]
            self.assertEqual([r["input"] for r in cases[:-3]],expected)
            if high==2:
                self.assertEqual(cases[1]["covers"],["lower","upper"])

    def test_no_overwrite(self):
        self.fs.write_bytes(b"keep")
        self.call(2,SPEC,FULL,"--out",self.fs)
        self.call(2,PLAN,FULL,"--draft-out",self.fs)
        self.call(2,ASK,FIRST,"--out",self.fs)
        self.assertEqual(self.fs.read_bytes(),b"keep")

    def test_independent_skill_folders(self):
        copies = {script.with_name("lesson.py").read_bytes() for script in (ASK,SPEC,PLAN)}
        self.assertEqual(len(copies),1)
        for script in (ASK,SPEC,PLAN):
            doc = (script.parents[1]/"SKILL.md").read_text(encoding="utf8")
            raw = re.search(r"\x60{3}json\n(.*?)\n\x60{3}",doc,re.S).group(1)
            self.save(self.source,json.loads(raw))
            if script == ASK:
                self.assertEqual(len(self.call(0,ASK,self.source)["questions"]),5)
            elif script == SPEC:
                self.assertEqual(self.call(0,SPEC,self.source)["state"],"classroom_draft")
            else:
                self.call(0,PLAN,self.source,"--draft-out",self.fs)
                self.assertEqual(len(self.call(0,PLAN,self.source,self.fs)["cases"]),8)


if __name__ == "__main__":
    unittest.main()
