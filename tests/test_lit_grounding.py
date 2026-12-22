#!/usr/bin/env python3
"""Offline unit tests for the literature grounding engine."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lit_grounding


class LiteratureGroundingTests(unittest.TestCase):
    def test_doi_extraction_deduplication_and_25_item_batches(self):
        dois = ["10.1234/example{:02d}".format(index) for index in range(26)]
        markdown = "\n".join("[P{:03d}] https://doi.org/{}".format(index + 1, doi) for index, doi in enumerate(dois))
        markdown += "\nDuplicate: DOI:10.1234/EXAMPLE00."
        extracted = lit_grounding.extract_dois(markdown)
        self.assertEqual(len(extracted), 26)
        self.assertEqual(extracted[0], "10.1234/example00")
        self.assertEqual(extracted[-1], "10.1234/example25")

        urls = lit_grounding.build_openalex_doi_urls(extracted, "reviewer@example.org")
        self.assertEqual(len(urls), 2)
        filters = [parse_qs(urlsplit(url).query)["filter"][0] for url in urls]
        self.assertEqual(filters[0].count("|"), 24)
        self.assertEqual(filters[1], "doi:https://doi.org/10.1234/example25")
        self.assertIn("mailto", parse_qs(urlsplit(urls[0]).query))

    def test_abstract_inverted_index_reconstruction_and_limit(self):
        inverted = {
            "The": [0],
            "mechanism": [1],
            "of": [2],
            "charge": [3],
            "transfer": [4],
            "was": [5],
            "tested.": [6],
        }
        self.assertEqual(
            lit_grounding.reconstruct_abstract(inverted),
            "The mechanism of charge transfer was tested.",
        )
        long_index = {"x{:019d}".format(index): [index] for index in range(100)}
        self.assertEqual(len(lit_grounding.reconstruct_abstract(long_index)), 600)

    def test_crossref_fallback_when_openalex_does_not_match(self):
        markdown = "[P007] Prior work used DOI 10.5555/fallback."
        api_status = lit_grounding.new_api_status()

        def fake_http(url, user_agent, timeout):
            if "api.openalex.org" in url:
                return {"results": []}, "ok", None, 0
            self.assertIn("api.crossref.org/works/10.5555/fallback", url)
            return {
                "message": {
                    "DOI": "10.5555/fallback",
                    "title": ["Fallback paper"],
                    "published-print": {"date-parts": [[2024, 4, 1]]},
                    "container-title": ["Journal of Test Results"],
                    "is-referenced-by-count": 17,
                    "abstract": "<jats:p>Crossref abstract text.</jats:p>",
                }
            }, "ok", None, 0

        with patch.object(lit_grounding, "_http_get_json", side_effect=fake_http):
            result = lit_grounding.audit_citations(markdown, api_status)

        self.assertEqual(result["resolved_count"], 1)
        record = result["records"][0]
        self.assertTrue(record["resolved"])
        self.assertEqual(record["resolution_source"], "crossref")
        self.assertEqual(record["title"], "Fallback paper")
        self.assertEqual(record["year"], 2024)
        self.assertEqual(record["reference_paragraphs"], ["[P007]"])
        self.assertEqual(api_status["crossref"]["successes"], 1)

    def test_offline_mode_skips_network_and_records_offline_status(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "extracted_main.md").write_text(
                "[P001] DOI 10.1111/offline.\n\n[ P002 ] no DOI here.", encoding="utf-8"
            )
            with patch.object(lit_grounding, "_http_get_json", side_effect=AssertionError("network called")):
                evidence, json_path, markdown_path = lit_grounding.run_grounding(
                    root,
                    prior_art_queries=["novel descriptor"],
                    rival_queries=["competing mechanism"],
                    offline=True,
                )

            self.assertEqual(evidence["api_status"]["openalex"]["status"], "offline")
            self.assertEqual(evidence["api_status"]["crossref"]["status"], "offline")
            self.assertEqual(evidence["citation_audit"]["records"][0]["resolution_status"], "offline")
            self.assertEqual(evidence["prior_art_checks"][0]["status"], "offline")
            self.assertTrue(json_path.exists())
            self.assertTrue(markdown_path.exists())

    def test_real_network_failure_is_recorded_as_offline_not_unresolved(self):
        import urllib.error
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "extracted_main.md").write_text("[P004] DOI 10.4444/network-down.", encoding="utf-8")
            with patch.object(lit_grounding.urllib.request, "urlopen", side_effect=urllib.error.URLError("no network")):
                evidence, _, _ = lit_grounding.run_grounding(root)
        self.assertEqual(evidence["api_status"]["openalex"]["status"], "offline")
        self.assertEqual(evidence["api_status"]["crossref"]["status"], "offline")
        self.assertEqual(evidence["citation_audit"]["records"][0]["resolution_status"], "offline")
        self.assertEqual(evidence["citation_audit"]["unresolved_dois"], [])

    def test_json_and_markdown_outputs_have_required_sections(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "reports"
            (root / "extracted_main.md").write_text("[P001] cited DOI 10.2222/sample.", encoding="utf-8")
            evidence, json_path, markdown_path = lit_grounding.run_grounding(
                root,
                prior_art_queries=["L1 prediction"],
                rival_queries=["alternative pathway"],
                out_dir=output,
                offline=True,
            )
            saved = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(
                set(saved),
                {"citation_audit", "prior_art_checks", "rival_mechanisms", "api_status"},
            )
            report = markdown_path.read_text(encoding="utf-8")
            self.assertIn("## Citation audit", report)
            self.assertIn("## Prior-art checks (L1/L2)", report)
            self.assertIn("## Rival mechanisms / counter-examples (L3)", report)
            self.assertIn("## API status", report)
            self.assertIn("10.2222/sample", report)

    def test_openalex_abstract_is_carried_into_audit(self):
        markdown = "[P012] DOI 10.3333/openalex."
        api_status = lit_grounding.new_api_status()
        payload = {
            "results": [{
                "doi": "https://doi.org/10.3333/openalex",
                "title": "OpenAlex paper",
                "publication_year": 2025,
                "primary_location": {"source": {"display_name": "Test Materials"}},
                "cited_by_count": 42,
                "abstract_inverted_index": {"A": [0], "real": [1], "abstract.": [2]},
            }]
        }
        with patch.object(lit_grounding, "_http_get_json", return_value=(payload, "ok", None, 0)):
            result = lit_grounding.audit_citations(markdown, api_status)
        row = result["records"][0]
        self.assertEqual(row["resolution_source"], "openalex")
        self.assertEqual(row["abstract_snippet"], "A real abstract.")
        self.assertEqual(row["venue"], "Test Materials")
        self.assertEqual(row["cited_by_count"], 42)

    def test_http_429_retries_once(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def read(self):
                return b'{"ok": true}'

        import urllib.error
        calls = [0]

        def fake_urlopen(request, timeout):
            calls[0] += 1
            if calls[0] == 1:
                raise urllib.error.HTTPError(request.full_url, 429, "rate limited", {}, None)
            return FakeResponse()

        with patch.object(lit_grounding.urllib.request, "urlopen", side_effect=fake_urlopen), patch.object(lit_grounding.time, "sleep"):
            payload, status, error, retries = lit_grounding._http_get_json(
                "https://api.example.test/works", "test-agent", 15
            )
        self.assertEqual(payload, {"ok": True})
        self.assertEqual(status, "ok")
        self.assertIsNone(error)
        self.assertEqual(retries, 1)
        self.assertEqual(calls[0], 2)


if __name__ == "__main__":
    unittest.main()
