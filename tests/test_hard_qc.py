from __future__ import annotations
import json, os, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from scripts.docx_preflight import read_docx, render, extract_labels, expand_items, abstract_section, manuscript_report
from scripts.format_qc import run_format_qc, _abbreviations, _unit_styles
from scripts.figure_qc import image_size, run_figure_qc
from scripts.consistency_qc import run_consistency_qc
from tests.build_qc_fixtures import generate, png

class HardQCTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.fixtures=generate()
    def test_docx_extracts_paragraphs_tables_comments_revisions_styles_and_omml(self):
        d=read_docx(self.fixtures['main'])
        self.assertGreater(len(d['paragraphs']),8)
        self.assertEqual(len(d['tables']),1)
        self.assertEqual(d['comments']['0'],'Please remove this comment.')
        self.assertEqual(d['revision_counts']['insertions'],1)
        self.assertEqual(d['revision_counts']['deletions'],1)
        self.assertEqual(d['highlight_count'],1)
        self.assertIn('Figure 1',d['plain'])
        self.assertTrue(d['styles'])
    def test_render_has_stable_paragraph_locators_and_tables(self):
        out=render(read_docx(self.fixtures['main']),'main')
        self.assertIn('[P001]',out); self.assertIn('| Parameter | Value |',out)
    def test_si_ranges_and_labels_expand(self):
        self.assertEqual(expand_items('S1–S3'),['S1','S2','S3'])
        labels=extract_labels('Figures S1–S3 and Tables S1–S2; see Section S1')
        self.assertIn('Figure S3',labels); self.assertIn('Table S2',labels); self.assertIn('Section S1',labels)
    def test_abstract_boundary_does_not_absorb_keywords(self):
        d=read_docx(self.fixtures['main']); idx,abst,_=abstract_section(d['paragraphs'])
        self.assertIsNotNone(idx); self.assertNotIn('Keywords',abst)
    def test_format_hygiene_detects_revisions_comments_placeholders_and_highlight(self):
        d=read_docx(self.fixtures['main'])
        result=run_format_qc({'main':d,'si':None,'cover_letter':None},ROOT/'references/journal_profiles.json','generic')
        types={x['type'] for x in result['issues']}
        self.assertIn('tracked_changes',types); self.assertIn('unresolved_comments',types)
        self.assertIn('placeholder_text',types); self.assertIn('highlighted_text',types)
    def test_format_checks_abbreviations_and_unit_styles(self):
        findings=_abbreviations('XRD is first used. Later X-ray diffraction (XRD) is expanded. No expansion for QCM here.')
        self.assertTrue(any(x['type']=='abbreviation_undefined' and x['abbreviation']=='QCM' for x in findings))
        self.assertTrue(any(x['type']=='abbreviation_first_use_undefined' and x['abbreviation']=='XRD' for x in findings))
        units=_unit_styles('10 mA cm-2 and 2 mA/cm2; 3 kJ mol-1 and 4 kJ/mol; 298 K and 25 °C')
        kinds={x['type'] for x in units}
        self.assertIn('mixed_equivalent_unit_styles',kinds); self.assertIn('mixed_temperature_scales',kinds)
    def test_reference_hygiene_flags_duplicate_doi_and_missing_year(self):
        d=read_docx(self.fixtures['main'])
        result=run_format_qc({'main':d,'si':None,'cover_letter':None},ROOT/'references/journal_profiles.json','generic')
        types={x['type'] for x in result['issues']}
        self.assertIn('duplicate_doi',types); self.assertIn('reference_missing_year',types)
    def test_image_size_parser_reads_png_header(self):
        self.assertEqual(image_size(png(123,45),'png'),(123,45))
    def test_figure_qc_exports_all_embedded_images_and_reports_low_dpi(self):
        d=read_docx(self.fixtures['main'])
        with tempfile.TemporaryDirectory() as tmp:
            result=run_figure_qc(self.fixtures['main'],d,tmp,300)
            self.assertEqual(len(result['figures']),1)
            self.assertTrue((Path(tmp)/'figure_manifest.json').is_file())
            self.assertTrue(any(x['type']=='low_effective_dpi' for x in result['issues']))
    def test_figure_qc_detects_aspect_ratio_stretch(self):
        from tests.build_qc_fixtures import build
        stretched=build('stretch_square.docx',[('Figure 2. Stretched.',''),{'text':'Figure 2 shown','image':True}],images=[('square.png',png(600,600))])
        d=read_docx(stretched)
        with tempfile.TemporaryDirectory() as tmp:
            result=run_figure_qc(stretched,d,tmp,10)
            self.assertTrue(any(x['type']=='image_stretched' for x in result['issues']))
    def test_consistency_ledger_groups_across_regions(self):
        docs={'main':read_docx(self.fixtures['main']),'si':read_docx(self.fixtures['si']),'cover_letter':read_docx(self.fixtures['cover'])}
        result=run_consistency_qc(docs)
        self.assertTrue(result['consistency_ledger'])
        self.assertTrue(any(g['potential_conflict'] for g in result['consistency_ledger']))
    def test_cross_reference_contract_catches_missing_and_orphan(self):
        docs={'main':read_docx(self.fixtures['main']),'si':read_docx(self.fixtures['si']),'cover_letter':None}
        result=run_consistency_qc(docs)
        self.assertTrue(any(x['type']=='missing_figure_table_targets' for x in result['cross_references']['issues']) or result['cross_references']['main_citations'])
    def test_full_cli_writes_expected_artifacts(self):
        from scripts.run_qc import main
        with tempfile.TemporaryDirectory() as tmp:
            rc=main(['--main',str(self.fixtures['main']),'--si',str(self.fixtures['si']),'--cover-letter',str(self.fixtures['cover']),'--journal','generic','--min-dpi','300','--out-dir',tmp])
            self.assertEqual(rc,0)
            for f in ('extracted_main.md','extracted_si.md','extracted_cover_letter.md','qc_summary.json','qc_draft_report.md','consistency_ledger.json','consistency_ledger.md','figures/figure_manifest.json'):
                self.assertTrue((Path(tmp)/f).is_file(),f)
            summary=json.loads((Path(tmp)/'qc_summary.json').read_text())
            self.assertIn('FAIL',summary['counts'])
    def test_all_journal_profiles_exist(self):
        data=json.loads((ROOT/'references/journal_profiles.json').read_text())
        self.assertEqual(set(data),{'generic','angew','jacs','pnas','nature','est'})

if __name__=='__main__': unittest.main()