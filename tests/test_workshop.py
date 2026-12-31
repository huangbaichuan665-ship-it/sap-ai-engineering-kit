"""Offline tests. All inputs are classroom exercises."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "skills/sap-requirements-analysis"
DRAW = ROOT / "skills/ai-drawio"
EXAMPLE = ROOT / "examples"
RENDER = DRAW / "scripts/render_model.py"
VALIDATE = ANALYSIS / "scripts/validate_model.py"


class WorkshopTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.notes = (EXAMPLE / "notes.txt").read_text(encoding="utf-8").splitlines()
        self.model = json.loads((EXAMPLE / "process.json").read_text(encoding="utf-8"))
        self.out = self.work / "out"

    def run_tool(self, script, *args):
        return subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", script, *args],
                              cwd=self.work, encoding="utf-8", capture_output=True, timeout=15)

    def render(self, success=True):
        model, notes = self.work / "process.json", self.work / "notes.txt"
        model.write_text(json.dumps(self.model, ensure_ascii=False), encoding="utf-8")
        notes.write_text("\n".join(self.notes), encoding="utf-8")
        before = model.read_bytes(), notes.read_bytes()
        result = self.run_tool(RENDER, model, notes, self.out)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(before, (model.read_bytes(), notes.read_bytes()))
        if not success:
            self.assertFalse(self.out.exists())
        return result

    def test_two_independent_copies_match(self):
        for name in ("scripts/validate_model.py", "references/process-model.md", "LICENSE"):
            self.assertEqual((DRAW / name).read_bytes(), (ANALYSIS / name).read_bytes())
        self.assertEqual((DRAW / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_practice_model_and_reproducible_files(self):
        result = self.run_tool(VALIDATE, EXAMPLE / "process.json", EXAMPLE / "notes.txt")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "status": "ready_for_draft", "revision": 1, "steps": 5, "flows": 5, "open": ["Q1"]})
        self.render()
        self.assertEqual({p.name for p in self.out.iterdir()},
                         {"review.drawio", "preview.svg", "trace.json"})
        for file in self.out.iterdir():
            self.assertEqual(file.read_text(encoding="utf-8"),
                             (EXAMPLE / "output" / file.name).read_text(encoding="utf-8"))

    def test_editable_nodes_decision_return_and_evidence(self):
        self.render()
        tree = ET.parse(self.out / "review.drawio")
        cells = tree.findall("./diagram/mxGraphModel/root/mxCell")
        by_id = {c.get("id"): c for c in cells}
        self.assertEqual(len(cells), len(by_id))
        self.assertEqual(sum(c.get("edge") == "1" for c in cells), 5)
        for lane in ("lane-L1", "lane-L2"):
            self.assertIn("swimlane;", by_id[lane].get("style"))
        for step, lane in (("START", "L1"), ("010", "L1"), ("020", "L2"),
                           ("030", "L1"), ("END", "L2")):
            node = by_id["step-" + step]
            self.assertEqual(node.get("parent"), "lane-" + lane)
            self.assertEqual(node.get("vertex"), "1")
            self.assertEqual("SAP" in node.get("value"), step == "010")
        self.assertIn("rhombus;", by_id["step-020"].get("style"))
        for i, (a, b, label) in enumerate([
            ("START", "010", "S1"), ("010", "020", "S1"), ("020", "END", "通过 · S2"),
            ("020", "030", "退回 · S3"), ("030", "020", "S3")
        ], 1):
            edge = by_id[f"flow-F{i}"]
            self.assertEqual((edge.get("source"), edge.get("target"), edge.get("value")),
                             ("step-" + a, "step-" + b, label))
        trace = json.loads((self.out / "trace.json").read_text(encoding="utf-8"))
        self.assertEqual(trace["cells"]["flow-F5"], {"S3": 3})
        self.assertEqual(set(trace["cells"]), {k for k in by_id if k.startswith(("flow-", "lane-", "step-"))})
        svg = ET.parse(self.out / "preview.svg")
        self.assertEqual(len(svg.findall(".//{*}polyline")), 5)
        self.assertIn("复核和修改分别在哪个系统完成？", "".join(svg.getroot().itertext()))

    def test_minimal_documented_example(self):
        doc = (ANALYSIS / "references/process-model.md").read_text(encoding="utf-8")
        snippet = re.search(r"\x60{3}json\n(.+?)\n\x60{3}", doc, re.S).group(1)
        self.model = json.loads(snippet)
        self.notes = ["学员手工检查练习卡后结束。"]
        self.assertIn("ready ", self.render().stdout)

    def test_manual_review_and_an_extra_resubmission_step(self):
        self.notes[1] = "复核人手工判断，选择通过后练习结束。"
        self.notes[2] = "退回时申请人手工修改，再交给原复核人。"
        for source, note in zip(self.model["sources"], self.notes):
            source["quote"] = note
        steps = self.model["steps"]
        steps[2]["system"] = "手工"
        steps[3].update(system="手工", label="修改练习卡")
        steps.insert(4, dict(steps[3], id="040", label="重新提交", system=None))
        flows = self.model["flows"]
        flows[-1]["to"] = "040"
        flows.append({"id": "F6", "from": "040", "to": "020", "refs": ["S3"], "label": None})
        self.model["questions"][0].update(affects=["040"], text="重提用什么系统？")
        self.render()
        root = ET.parse(self.out / "review.drawio")
        self.assertIn("020 · 手工", root.find(".//mxCell[@id='step-020']").get("value"))
        self.assertEqual(root.find(".//mxCell[@id='flow-F6']").get("source"), "step-040")

    def test_invalid_references_and_graphs_stop_before_writing(self):
        for section, pos, changes in [
            ("sources", 0, {"line": 2}), ("sources", 2, {"line": 0}),
            ("flows", 4, {"refs": []}), ("flows", 4, {"refs": ["S9"]}),
            ("flows", 4, {"to": "MISSING"}), ("flows", 4, {"to": "START"}),
            ("flows", 3, {"label": "通过"}), ("flows", 3, {"label": None}),
            ("steps", 3, {"system": "SAP"}), ("steps", 2, {"lane": "L9"}),
            ("steps", 3, {"id": "010"}), ("steps", 3, {"label": "长" * 60}),
            ("questions", 0, {"severity": "blocking"}), ("questions", 0, {"affects": ["020"]}),
        ]:
            with self.subTest(section=section, change=changes):
                original = self.model[section][pos]
                self.model[section][pos] = {**original, **changes}
                self.render(success=False)
                self.model[section][pos] = original

    def test_blocked_or_prematurely_ready(self):
        for state in ("blocked", "ready"):
            self.model["status"] = state
            self.render(success=False)

    def test_quote_changed_after_review(self):
        self.notes[2] = "退回后结束练习。"
        self.render(success=False)

    def test_escapes_text_and_omits_proposals(self):
        self.model["title"] = "A & B <练习>"
        self.model["proposals"] = ["建议增加第三个角色"]
        self.render()
        for name in ("preview.svg", "review.drawio"):
            data = (self.out / name).read_bytes()
            ET.fromstring(data)
            self.assertIn(b"A &amp; B &lt;", data)
            self.assertNotIn("第三个角色", data.decode("utf-8"))

    def test_output_is_not_overwritten(self):
        self.out.mkdir()
        keep = self.out / "review.drawio"
        keep.write_bytes(b"keep")
        result = self.run_tool(RENDER, EXAMPLE / "process.json", EXAMPLE / "notes.txt", self.out)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(keep.read_bytes(), b"keep")
        self.assertEqual(list(self.out.iterdir()), [keep])


if __name__ == "__main__":
    unittest.main()
