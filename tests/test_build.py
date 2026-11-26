"""Regression checks for source-date fidelity and read-only drift detection."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "scripts" / "build.py"


class BuildTests(unittest.TestCase):
    def test_partial_source_dates_keep_their_precision(self):
        sources = json.loads((ROOT / "data/sources.json").read_text())["sources"]
        graph = json.loads((ROOT / "data/knowledge_graph.jsonld").read_text())
        nodes = {node["@id"]: node for node in graph["@graph"]}
        partial = [source for source in sources if source.get("source_date") and len(source["source_date"]) < 10]
        self.assertTrue(partial, "The snapshot contains partial dates that exercise this regression.")
        self.assertIsInstance(graph["@context"]["sourceDate"], str)
        for source in partial:
            with self.subTest(source=source["label"]):
                node = nodes["urn:ccc-telephony:" + source["id"]]
                self.assertEqual(node["sourceDate"], source["source_date"])
                self.assertEqual(node["sourceDatePrecision"], "year" if len(source["source_date"]) == 4 else "month")

    def test_check_detects_drift_without_rewriting_files(self):
        with tempfile.TemporaryDirectory(prefix="ccc-phone-build-") as directory:
            root = Path(directory)
            for name in ("data", "docs"):
                shutil.copytree(ROOT / name, root / name)
            (root / "scripts").mkdir()
            shutil.copyfile(ROOT / "scripts/report.css", root / "scripts/report.css")
            target = root / "data/claims.jsonl"
            target.write_text("deliberately stale export\n")
            before = {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}
            checked = subprocess.run(
                [sys.executable, str(BUILD), "--root", str(root), "--check"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            self.assertEqual(checked.returncode, 1, checked.stderr)
            self.assertIn("data/claims.jsonl", checked.stderr)
            after = {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
