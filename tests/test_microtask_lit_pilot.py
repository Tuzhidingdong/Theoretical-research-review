import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import microtask_lit_pilot as mt  # noqa: E402


class MicrotaskLitPilotTests(unittest.TestCase):
    def test_bm25_paragraph_recall_ranks_relevant_paragraph_first(self):
        paragraphs = [
            {"locator": "Main [P001]", "paragraph_id": "P001", "text": "Zinc anode dendrite growth and hydrogen evolution."},
            {"locator": "Main [P002]", "paragraph_id": "P002", "text": "Buffer additive interfacial pH control in aqueous zinc batteries."},
            {"locator": "Main [P003]", "paragraph_id": "P003", "text": "Bayesian meta-analysis of lifetime data."},
        ]
        result = mt.match_passages(
            [{"id": "Q1", "question": "How does a buffer additive control interfacial pH?"}],
            paragraphs, top_k=2, max_words=500)
        task = result["tasks"][0]
        self.assertEqual(task["passages"][0]["paragraph_id"], "P002")
        self.assertEqual(task["passages"][0]["locator"], "Main [P002]")
        self.assertLessEqual(len(task["passages"]), 2)

    def test_snowball_deduplicates_seed_and_neighbour_records(self):
        seeds = [{"doi": "10.1/a", "openalex_id": "W1", "title": "Seed A"}]
        referenced = [
            {"doi": "10.1/a", "openalex_id": "W1", "title": "Seed A"},
            {"doi": "10.1/b", "openalex_id": "W2", "title": "Ref B"},
            {"doi": "10.1/b", "openalex_id": "W2", "title": "Ref B duplicate"},
        ]
        cited = [
            {"doi": "10.1/a", "openalex_id": "W1", "title": "Seed A again"},
            {"doi": "10.1/c", "openalex_id": "W3", "title": "Citing C"},
        ]
        merged = mt.merge_snowball(seeds, referenced, cited, limit=10)
        keys = [(r.get("openalex_id"), r.get("doi")) for r in merged]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual([r["openalex_id"] for r in merged], ["W2", "W3"])

    def test_low_peer_coverage_forces_low_coverage_downgrade(self):
        verdict = {"scientific_question": "Q?", "peer_niche": "L2",
                   "positioning": "Strong L2 candidate.", "bound_dois": []}
        card = mt.build_landscape_card(verdict, peer_pool=[{"doi": "10.1/x"}, {"doi": "10.1/y"}],
                                       review_corpus={"reviews": []})
        self.assertIn("LOW_COVERAGE", card)
        self.assertIn("forced by peer_pool < 3", card)
        self.assertNotIn("`L2`", card)

    def test_scorecard_computes_totals_and_marks_abstract_only_blind_spot(self):
        exam = {"questions": [
            {"id": "Q1", "status": "addressed", "manuscript_locator": "Main [P020]",
             "manuscript_quote": "quote one", "source_review_doi": "10.1/r1", "source_quote": "sq1"},
            {"id": "Q2", "status": "acknowledged_only", "source_review_doi": "10.1/r1"},
            {"id": "Q3", "status": "not_addressed", "source_review_doi": "10.1/r2"},
        ]}
        corpus = {"reviews": [{"doi": "10.1/r2", "access_mode": "abstract_only"}]}
        card = mt.build_scorecard(exam, corpus)
        self.assertIn("addressed / total = 1 / 3", card)
        self.assertIn("FULL-TEXT BLIND SPOT", card)
        self.assertIn("abstract_only: 10.1/r2", card)
        self.assertIn("Main [P020]", card)

    def test_verify_doi_falls_back_to_datacite(self):
        calls = []

        def fake_http_json(url, timeout=mt.DEFAULT_TIMEOUT):
            calls.append(url)
            if "api.crossref.org" in url:
                return None, "error", "HTTP 404"
            if "api.datacite.org" in url:
                return {"data": {"attributes": {
                    "titles": [{"title": "Zenodo archive"}],
                    "publicationYear": 2026, "publisher": "Zenodo"}}}, "ok", None
            return None, "error", "unexpected url"

        original = mt._http_json
        mt._http_json = fake_http_json
        try:
            result = mt.verify_doi("10.5281/zenodo.25440672")
        finally:
            mt._http_json = original
        self.assertEqual(result["registry"], "datacite")
        self.assertEqual(result["title"], "Zenodo archive")
        self.assertTrue(any("api.datacite.org" in c for c in calls))


if __name__ == "__main__":
    unittest.main()
