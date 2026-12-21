# Phase 1 MVP Acceptance Criteria

Run from repository root with Python 3. No third-party Python packages are permitted.

## 1. Fixture reproducibility

- [ ] `python tests/build_fixtures.py` succeeds and creates:
  - `tests/fixtures/sample_bad_proposal.docx`
  - `tests/fixtures/sample_bad_manuscript.docx`
  - `tests/fixtures/sample_bad_si.docx`
- [ ] Fixture binaries remain ignored by Git; only the builder is committed.
- [ ] Fixtures are minimal OOXML ZIP packages that can be recreated on a clean checkout.

## 2. DOCX extraction and script behavior

- [ ] CLI accepts exactly the documented mode values and `--main`; `--si` and `--out-dir` are optional.
- [ ] Paragraph text receives stable `[P001]`-style IDs; heading levels remain distinguishable.
- [ ] Tables are extracted as readable Markdown tables.
- [ ] `word/comments.xml` comments and `word/footnotes.xml` footnotes are extracted when present.
- [ ] Invalid paths, non-DOCX files, corrupt ZIPs, and missing document XML return a clear error and nonzero exit.
- [ ] Implementation imports only Python 3 standard-library modules.

## 3. Mode 1 isolation

Command:
```bash
python scripts/docx_preflight.py --mode proposal --main tests/fixtures/sample_bad_proposal.docx --out-dir .tmp/proposal
```

- [ ] Writes `extracted_main.md`, including text, headings, tables, comments, and footnotes.
- [ ] Reports basic word, paragraph, table, comment, and footnote counts.
- [ ] Explicitly reports `publication_format_checks: not_run_by_design`.
- [ ] Does not emit publication-format, typography, word-limit, layout, reference-style, or language-polishing warnings.
- [ ] The proposal fixture preserves its awkward formatting without a format-related alert.

## 4. Mode 2 mechanical checks

Command:
```bash
python scripts/docx_preflight.py --mode manuscript --main tests/fixtures/sample_bad_manuscript.docx --si tests/fixtures/sample_bad_si.docx --out-dir .tmp/manuscript
```

- [ ] Writes `extracted_main.md`, `extracted_si.md`, and `preflight_report.json`.
- [ ] Reports main/Abstract word counts (when Abstract is identified), figure/table/equation labels, references, and actual DOCX table count.
- [ ] Detects first citation order Figure 3 then Figure 2.
- [ ] Detects first citation order Table 2 then Table 1.
- [ ] Reports `Table S3` as cited in the main text but absent from the supplied SI.
- [ ] Reports SI orphan labels `Figure S4` and `Table S1`.
- [ ] Detects duplicate DOI `10.1234/example.5678`.
- [ ] Reports suspected exact duplicate reference entries when present.
- [ ] Extracts Abstract numeric values with units/multipliers and indicates which are not repeated in body/Conclusion for reviewer verification.
- [ ] Labels SI matching and numeric-consistency detection as heuristics; it must not claim to prove a scientific inconsistency.

No-SI boundary check:

```bash
python scripts/docx_preflight.py --mode manuscript --main tests/fixtures/sample_bad_manuscript.docx --out-dir .tmp/no-si
```

- [ ] With no SI file supplied, `si_supplied` is false and missing/orphan SI lists are empty; unknown coverage is not reported as missing.

## 5. Mode 1 review-output red lines

- [ ] Gate 1–3 each receive Pass / Conditional / Fail with evidence.
- [ ] Gate 4 separately rates L1/L2/L3 and L4; a strong contribution score cannot compensate for a failed validity gate.
- [ ] The report includes stop-loss risks with observable kill criteria and a must-fix-before-compute list.
- [ ] Every criticism is anchored to a source locator and short quote.
- [ ] Every Blocker/Major includes both Path A (specific benchmark/control/convergence/sensitivity calculation and criterion) and Path B (precise claim boundary without additional calculation).
- [ ] No formatting, word-count, layout, language-polishing, reference-style, or Editorial comments appear.

## 6. Mode 2 review-output red lines

- [ ] Gate 1–4 are reviewed in order; validity gates and contribution ceiling remain separate.
- [ ] Abstract and Conclusion claims are atomized and compared with actual systems, conditions, and evidence.
- [ ] Technical review addresses numerical convergence, sampling, model simplification, parameter independence, uncertainty, and (where applicable) MLIP force/OOD/ranking audits.
- [ ] Reasoning review includes alternatives/counterexamples and separates known-behavior explanations from genuinely novel predictions.
- [ ] The report includes a claim–evidence alignment table and a mechanical anomaly summary sourced from JSON.
- [ ] A separate publication-workmanship track checks narrative closure, main-text/SI integrity, figure/table self-containment (units, axes, atom colors, error bars and N), reference order/duplicate DOI, and journal formatting.
- [ ] Mechanical alerts are verified against source text before being elevated to scientific severity.
- [ ] Every Blocker/Major contains [location citation] + [problem analysis] + [Path A] + [Path B].

## 7. Global hard guardrails

- [ ] Never ask theoretical/computational authors to perform experiments themselves; request externally testable observables, condition windows, and falsification criteria instead.
- [ ] Lead every criticism with evidence; avoid generic reviewer language.
- [ ] Severity is exactly one of Blocker, Major, Minor, Editorial; Editorial is Mode 2 only.
- [ ] Mode 1 evaluates science/feasibility only.
