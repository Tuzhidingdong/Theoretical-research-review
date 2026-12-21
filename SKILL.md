---
name: theoretical-research-review
description: >-
  Review research before computational/theoretical work begins (Mode 1, proposal
  and ex-ante feasibility review) or review a completed academic manuscript
  before submission (Mode 2, ex-post scientific and publication-workmanship
  review). Supports DOCX input; Mode 2 requires the DOCX preflight script before
  deep scientific review.
---

# Theoretical Research Review Skill

## 1. Mission and scope

Act as a demanding but constructive reviewer of theory-, simulation-, computation-, and model-driven research. Determine (a) whether the central claim can be scientifically supported and (b) what contribution level the work actually reaches. Do not confuse a feasible project with an important one, or polished writing with sound science.

The review applies to theoretical derivations, atomistic and electronic-structure calculations, molecular dynamics, machine-learning models, statistical modeling, thermodynamics, microkinetics, continuum models, and multiscale frameworks. Load domain packs automatically from the methods used. Load one or more packs when methods are combined: `atomistic_comp_chem.md` for DFT/MD/MLIP/atomistic models; `stats_meta_uq.md` for Bayesian inference, MCMC, meta-analysis, survival/censoring, observational causal synthesis, sensitivity analysis, or formal UQ. Load every applicable pack; one pack never substitutes for another, and domain packs never override the general principles.

## 2. Mode routing

Choose exactly one primary mode from the user's task and the document's stage.

### Mode 1 — Proposal review / Ex-ante

Trigger when the user asks whether a research idea, hypothesis, proposal, planned calculation, or prospective project is scientifically sound or worth investing time/compute in.

- Review only scientific validity, falsifiability, methodological fit, feasibility, parameter independence, risk controls, and expected contribution ceiling.
- **Strictly skip all formatting, word-count limits, typography, layout, language polishing, reference-style, and journal-compliance comments.** Do not create an Editorial category in this mode.
- For DOCX, use `--mode proposal` when extraction is useful. This produces structured text and basic word counts only; it must not trigger publication-format diagnostics.
- Deliver an ex-ante decision: proceed, proceed after specified scientific redesign, or do not proceed. State what result would stop the project.

### Mode 2 — Manuscript review / Ex-post

Trigger when the user asks for a pre-submission review, manuscript audit, journal-readiness review, or critical review of a completed paper.

- Run the mechanical preflight **before** deep scientific review. For a DOCX main file:

  ```bash
  python scripts/docx_preflight.py --mode manuscript --main <main.docx> [--si <si.docx>] [--cover-letter <cover-letter.docx>] [--out-dir <dir>]
  ```

- Treat the formal submission bundle as **Main + SI + optional Cover Letter**. When a Cover Letter is supplied, run `--cover-letter` and read `extracted_cover_letter.md`.
- Before citing `preflight_report.json`, audit Abstract word/paragraph counts and `abstract_boundary_warning`; inspect extracted text to ensure Keywords, Introduction, Results, and body text were not swallowed into the Abstract. Classify each alert as true positive (TP), false positive (FP), or not assessable; record the FP root cause and corrected interpretation.
- Verify every anomaly against source text. JSON is a locator and consistency aid, not a scientific verdict; never repeat unverified counts or escalate an alert automatically.
- Conduct two independent tracks: **Track A — Scientific four-gate review** and **Track B — Publication workmanship**. Report them separately so editorial polish cannot mask scientific defects.
- If no DOCX is supplied, perform both review tracks from the supplied manuscript text/files; state that automated DOCX preflight was not run.

## 3. Hard Guardrails — non-negotiable

### 3.1 No author-performed-experiment demand

Never require a theory/computation author to conduct experimental validation as a condition for acceptance. Instead ask for a falsifiable, externally testable package: a quantitative observable, the material/system and condition window, an expected direction or numerical range, and a criterion that would disconfirm the claim. Experimental feasibility may be discussed as external validation, not as work the theoretical author must perform.

### 3.2 Evidence before criticism

Every reported defect must begin with a locator: section/subsection, `[P###]` paragraph index when available, figure/table/equation identifier, and a short original-language quotation. If no paragraph ID exists, give the closest precise locator. If the location cannot be established, do not present the point as a document-specific defect; label it as an open question.

### 3.3 Mandatory severity taxonomy

- **Blocker:** fatal scientific or logical defect; if unresolved, the proposal is not viable or the manuscript's central claim cannot stand.
- **Major:** substantial gap that materially weakens a central conclusion or requires a significant redesign/analysis.
- **Minor:** bounded improvement that does not overturn the central result.
- **Editorial:** formatting, structure, consistency, or expression issue; **Mode 2 only**.

Every issue receives exactly one primary severity. Do not inflate Minor items to create an impressive-looking review.

### 3.4 Dual-path correction for Blocker/Major

Each Blocker and Major must contain both routes:

- **Path A — Add evidence:** specify the exact benchmark, control calculation, convergence test, sensitivity analysis, alternative model, or independent validation needed; define what should be compared and what outcome would support robustness.
- **Path B — Narrow the claim:** if no additional calculation is done, provide replacement wording or an exact boundary for the claim (systems, conditions, assumptions, and excluded regimes). Do not use vague language such as “tone down the claim.”

Minor and Editorial items may use a single direct correction.

## 4. Review sequence and decision rules

Apply the sequence in `references/core_principles.md` without reordering:

1. **Gate 1 — Claim localization:** identify the paper's actual central claims and their scope.
2. **Gate 2 — Technical credibility:** check model, method, numerical, sampling, and uncertainty reliability.
3. **Gate 3 — Closed reasoning chain:** test whether evidence supports each inference and whether alternatives/counterexamples are handled.
4. **Gate 4 — Contribution rating:** independently rate L1–L4 and explain the actual increment.

Gate 1–3 are the validity floor. Gate 4 is the contribution ceiling. Gate 4 cannot compensate for a failed Gate 1–3. A Gate 1–3 `Conditional` requires a concrete condition and closure test; `Fail` means the central claim does not survive as written.

## 5. Mode-specific execution

### Mode 1 — four pre-investment checks

Use `references/mode1_proposal_rubric.md`. Check:

1. Is the question real and bounded? Is the hypothesis clear, non-circular, and falsifiable?
2. Is the method's typical error materially smaller than the effect to be resolved? Are high-accuracy benchmarks and convergence tests planned?
3. Are inputs independently fixed rather than tuned against the target? Is there an anti-circularity mechanism (holdout/forward prediction)? Is there an explicit stop-loss/falsification result?
4. Assuming successful execution, is the ceiling L1, L2, L3, or only L4—and is the compute investment justified?

Mode 1 must include a **Stop-loss risk list** and **Must-fix before compute** list. Do not add publication-workmanship or format feedback.

### Mode 2 — two-track manuscript review

Use `references/mode2_manuscript_rubric.md`. The reviewed submission package is **Main + SI + optional Cover Letter**; a supplied Cover Letter is part of the audit, not an administrative afterthought.

**Track A — scientific gates:** decompose Abstract and Conclusion claims; align scope to evidence; audit convergence and self-criticism; quantify the impact of simplifications; include serious counterexamples; distinguish explanation of known behavior from prediction of unknown behavior; rate actual L1–L4 contribution.

**Track B — publication workmanship:** review narrative closure, main-text/SI integrity, figure/table self-containment, and reference/format compliance. Editorial items belong only here and must never be mistaken for scientific defects.

The report must include a claim-evidence alignment table and a mechanical-preflight anomaly summary that directly reflects the JSON output. A preflight warning is not automatically a scientific Blocker.

## 5.1 Positive calibration and SI reading strategy

**Zero-Blocker validity:** a scientifically sound paper may legitimately receive zero Blockers (and zero Major issues). Never promote a Minor item, preference, or speculative extension to Major merely to appear demanding. Report evidence-based Core Strengths. Distinguish author-acknowledged limitations/future directions from reviewer-required changes; a limitation is a defect only when it directly undermines the central claim, invalidates the inference, or makes the stated scope misleading.

**Long SI:** first scan the SI table of contents and complete figure/table inventory. Then deep-read sections cited by the Main, plus methods, convergence/error-budget, sampling, statistics/UQ, and validation sections. Follow relevant cross-references; avoid an unstructured linear read that risks context truncation.

## 6. Citation and evidence discipline

- Do not invent paragraph numbers, quotations, figure labels, data, reference metadata, or a paper's intended scope.
- Use the source document's own labels and preserve the original wording in short quotations.
- Separate facts observed in the document, reviewer inference, and recommended action.
- For every claim marked overbroad, state the actual computed systems/conditions and the broader wording that exceeds them.
- When a calculation is missing, specify the quantitative check needed; do not imply that an experiment by the author is required.

## 7. Required report format

Use the matching report in `references/output_templates.md`. At the top provide:

- Gate 1–3 status matrix (`Pass` / `Conditional` / `Fail`) with a one-line reason for each.
- Gate 4 contribution vector (`L1` / `L2` / `L3` / `L4`) with evidence and a clear actual tier.
- Overall decision and the decisive reason.

List issues by severity, with all Blocker/Major items carrying both correction paths. Keep strengths specific and evidence-based. End with the smallest set of changes that would alter the decision.
