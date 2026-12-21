# Theoretical Research Review

A two-mode review Skill for theory-, computation-, and model-driven research. It separates **whether a project can stand up scientifically** from **how strong and publication-ready a completed manuscript is**.

## Modes

- **Mode 1 — Proposal / Ex-ante:** assess the research question, falsifiable hypothesis, method-to-signal ratio, computational feasibility, independent parameterization, stopping rules, and likely contribution ceiling. Ignore formatting, word limits, layout, language polishing, and reference style.
- **Mode 2 — Manuscript / Ex-post:** run the scientific four-gate review and a separate publication-workmanship track. For `.docx`, the mechanical preflight is mandatory before scientific review.

## Quick start

The Skill entry point is [`SKILL.md`](SKILL.md). Read the general decision framework in `references/core_principles.md`, then the matching mode rubric. For atomistic/computational chemistry, load `references/domain_packs/atomistic_comp_chem.md`; for Bayesian, meta-analysis, censoring, sensitivity, or UQ methods, also load `references/domain_packs/stats_meta_uq.md`. Load every relevant pack for mixed-method papers.

### DOCX preflight (Python 3 standard library only)

```bash
# Generate reproducible minimal fixtures
python tests/build_fixtures.py

# Proposal: extraction + basic word count only; no publishing/format warnings
python scripts/docx_preflight.py \
  --mode proposal \
  --main tests/fixtures/sample_bad_proposal.docx \
  --out-dir .preflight/proposal

# Manuscript: extraction + deterministic mechanical checks
python scripts/docx_preflight.py \
  --mode manuscript \
  --main tests/fixtures/sample_bad_manuscript.docx \
  --si tests/fixtures/sample_bad_si.docx \
  --cover-letter tests/fixtures/sample_good_cover_letter.docx \
  --out-dir .preflight/manuscript
```

The command writes `extracted_main.md`; when SI is supplied it also writes `extracted_si.md`, and when a Cover Letter is supplied it writes `extracted_cover_letter.md` with `[CL-P###]` identifiers. Manuscript mode additionally writes `preflight_report.json`, including Cover Letter counts and an Abstract-boundary warning when manual verification is needed. Without `--out-dir`, output goes to `<main-file-stem>_preflight/` beside the main DOCX.

## Review invariants

1. Never ask theory/computation authors to perform experiments themselves. Request externally testable quantitative observables, condition windows, and falsification criteria instead.
2. Anchor every criticism to the manuscript/proposal: paragraph ID, section, figure/table/equation, and a short quotation where possible.
3. Classify every issue as `Blocker`, `Major`, `Minor`, or `Editorial` (Editorial is Mode 2 only).
4. Every Blocker/Major must include both **Path A — add evidence** and **Path B — narrow the claim**.
5. Gate 1–3 establish validity; Gate 4 rates the contribution ceiling. A high novelty score cannot compensate for a failed validity gate.

## Outputs

Use the structured report formats in `references/output_templates.md`. Keep scientific judgment distinct from deterministic preflight alerts. The preflight is a locator and consistency aid, not a scientific reviewer or a citation-verification service.

## Scope and limitations

The MVP supports `.docx` OOXML files. It does not render page images, validate journal-specific typography automatically, resolve DOI metadata online, interpret equations, or establish scientific correctness. Figure/table citation order, SI label matching, and abstract-number matching are deterministic heuristics and require reviewer confirmation. The parser intentionally has no third-party dependencies.

See [`tests/acceptance_criteria.md`](tests/acceptance_criteria.md) for the MVP acceptance contract.
