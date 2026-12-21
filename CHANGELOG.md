# Changelog

## v1.0.0 — 2026-12-21

### Phase 1 — Review Skill MVP
- Added a two-mode review framework for research proposals and completed manuscripts.
- Established scientific review gates, publication-workmanship checks, evidence/citation discipline, and structured reporting templates.
- Added an atomistic/computational chemistry domain pack and proposal/manuscript rubrics.

### Phase 2 — DOCX preflight and review calibration
- Added standard-library OOXML DOCX extraction, including tracked-change handling, tables, comments, footnotes, and Office Math.
- Added Main/SI/Cover Letter bundle extraction, SI label cross-reference checks, citation-order and duplicate-DOI diagnostics, and abstract-boundary warnings.
- Added a statistical modeling, meta-analysis, censoring, sensitivity-analysis, and uncertainty-quantification domain pack.
- Calibrated the review framework to distinguish scientific blockers from limitations, preferences, and publication-workmanship issues.
- Fixed reference-list termination at unstyled back-matter headings and caption labels; separated structural SI sections from citeable Figure/Table/Note objects.
- Expanded heuristic numeric extraction for scientific multipliers and common units, including Å, ps, h, and g cm-3.

### Validation
- Regression suite: `python -m unittest discover -s tests -v`.
- The target manuscript acceptance check (`Main_Manuscript_Angew.docx`, expected 27 references) remains a separate input-dependent validation.
