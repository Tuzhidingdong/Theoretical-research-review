# Theoretical Research Review — Hard-QC v1

A focused **pre-submission hard-quality-control Skill** for Word manuscript packages. It checks document hygiene, journal-profile screening limits, image assets/layout metadata, cross-references, and candidate numeric inconsistencies across Main, SI, and Cover Letter.

**Out of scope:** scientific validity, novelty, significance, contribution grading, adversarial scientific review, literature grounding, and physical/numerical research audits.

## Quick start

```bash
python scripts/run_qc.py --main manuscript.docx \
  --si supporting_information.docx \
  --cover-letter cover_letter.docx \
  --journal generic --min-dpi 300 --out-dir submission_qc
```

Omit `--si` or `--cover-letter` when not supplied. `--journal` accepts `generic`, `angew`, `jacs`, `pnas`, `nature`, or `est`.

## Outputs

- `extracted_main.md`, optional `extracted_si.md` and `extracted_cover_letter.md`.
- `figures/`: embedded media exported unchanged and `figure_manifest.json` with dimensions, placement, effective DPI, aspect-ratio distortion, and caption candidates.
- `consistency_ledger.json` / `.md`: grouped cross-region numerical observations and manual-verification candidates.
- `qc_summary.json`: consolidated `FAIL`, `WARN`, and `INFO` findings.
- `qc_draft_report.md`: deterministic findings plus image-by-image and numeric-ledger human checks.

## Engines

- `docx_preflight.py`: OOXML paragraphs, tables, OMML math text, comments, tracked changes, styles, image relationships and extents.
- `format_qc.py`: revision/comment/placeholder hygiene, journal profiles, abbreviation definition candidates, unit style, reference-list hygiene.
- `figure_qc.py`: embedded image extraction, standard-library image headers and optional Pillow enhancement, DPI, stretch and page-width checks.
- `consistency_qc.py`: figure/table/SI cross-reference checks and a region-keyed numeric ledger.
- `run_qc.py`: one-command orchestrator.

## Test

Pure standard-library fixtures include actual embedded low-DPI and stretched PNG files:

```bash
python -m unittest discover -s tests -v
```

`references/journal_profiles.json` contains editable screening defaults, not a substitute for current journal/ article-type author instructions. Numerical grouping and abbreviation parsing are heuristics that require human confirmation.
