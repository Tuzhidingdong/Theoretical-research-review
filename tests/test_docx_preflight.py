#!/usr/bin/env python3
"""Regression tests for Phase 2 DOCX extraction and false-positive calibration."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
SCRIPT = ROOT / "scripts" / "docx_preflight.py"


class DocxPreflightPhase2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, str(ROOT / "tests" / "build_fixtures.py")], check=True, capture_output=True, text=True)

    def run_cli(self, *args):
        out = Path(tempfile.mkdtemp(prefix="docx-preflight-test-"))
        cmd = [sys.executable, str(SCRIPT), "--mode", "manuscript", "--main", str(args[0]), "--out-dir", str(out)]
        for flag, value in zip(args[1::2], args[2::2]):
            cmd.extend([flag, str(value)])
        proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return out, json.loads(proc.stdout)

    def test_edge_abstract_omml_and_si_ranges(self):
        out, _ = self.run_cli(FIXTURES / "sample_edge_manuscript.docx", "--si", FIXTURES / "sample_edge_si.docx")
        report = json.loads((out / "preflight_report.json").read_text(encoding="utf-8"))
        extracted = (out / "extracted_main.md").read_text(encoding="utf-8")
        stats = report["statistics"]
        self.assertEqual(stats["abstract_word_count"], 150)
        self.assertEqual(stats["abstract_paragraph_count"], 1)
        self.assertEqual(stats["equation_label_count"], 1)  # OMML only; Zn(002) is not an equation.
        self.assertEqual(stats["reference_entry_count"], 1)  # 1. Introduction is not a reference.
        self.assertIn("[MATH: E = mc^2]", extracted)
        self.assertNotIn("DELETED_REVISION_TEXT", extracted)
        self.assertIn("INSERTED_REVISION_TEXT", extracted)
        self.assertEqual(report["si_cross_references"]["missing_in_si"], [])
        self.assertIn("Figure S3", report["si_cross_references"]["main_text_references"])
        self.assertIn("Table S2", report["si_cross_references"]["main_text_references"])
        self.assertNotIn("Keywords:", "\n".join(extracted.splitlines()[3:5]))
        self.assertIsNone(report["abstract_boundary_warning"])

    def test_bad_fixture_retains_four_original_warning_classes(self):
        out, _ = self.run_cli(FIXTURES / "sample_bad_manuscript.docx", "--si", FIXTURES / "sample_bad_si.docx")
        report = json.loads((out / "preflight_report.json").read_text(encoding="utf-8"))
        kinds = {issue["type"] for issue in report["issues"]}
        self.assertTrue({"figure_citation_order", "table_citation_order", "missing_si_items", "duplicate_doi"}.issubset(kinds))
        self.assertEqual(report["statistics"]["reference_entry_count"], 3)

    def test_good_bundle_has_no_mechanical_alerts_and_cover_letter_ids(self):
        out, _ = self.run_cli(FIXTURES / "sample_good_manuscript.docx", "--si", FIXTURES / "sample_good_si.docx",
                              "--cover-letter", FIXTURES / "sample_good_cover_letter.docx")
        report = json.loads((out / "preflight_report.json").read_text(encoding="utf-8"))
        cl = (out / "extracted_cover_letter.md").read_text(encoding="utf-8")
        self.assertEqual(report["issues"], [])
        self.assertTrue(report["cover_letter_supplied"])
        self.assertGreater(report["cover_letter_word_count"], 0)
        self.assertEqual(report["cover_letter_paragraph_count"], 4)
        self.assertIn("[CL-P001]", cl)

    def test_mode1_contract_and_comment_deduplication(self):
        out = Path(tempfile.mkdtemp(prefix="docx-preflight-proposal-"))
        proc = subprocess.run([sys.executable, str(SCRIPT), "--mode", "proposal", "--main",
                               str(FIXTURES / "sample_bad_proposal.docx"), "--out-dir", str(out)],
                              check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(proc.stdout)["issues"], [])
        extracted = (out / "extracted_main.md").read_text(encoding="utf-8")
        self.assertEqual(extracted.count("[Comment #0]"), 1)
        self.assertNotIn("## Comments", extracted)


if __name__ == "__main__":
    unittest.main()