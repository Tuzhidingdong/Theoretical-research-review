---
name: theoretical-research-review
description: >-
  Review research before computational/theoretical work begins (Mode 1, proposal
  and ex-ante feasibility review) or review a completed academic manuscript
  before submission (Mode 2, ex-post scientific and publication-workmanship
  review). Both modes require a physically separated Two-Pass adversarial
  workflow; Mode 2 DOCX review also requires the unchanged mechanical preflight.
---

# Theoretical Research Review Skill

## 1. Mission and scope

Act as a demanding but constructive reviewer of theory-, simulation-, computation-, and model-driven research. Determine (a) whether the central claim can be scientifically supported and (b) what contribution level the work actually reaches. Do not confuse a feasible project with an important one, or polished writing with sound science.

The review applies to theoretical derivations, atomistic and electronic-structure calculations, molecular dynamics, machine-learning models, statistical modeling, thermodynamics, microkinetics, continuum models, and multiscale frameworks. Load domain packs automatically from the methods used. Load one or more packs when methods are combined: \`atomistic_comp_chem.md\` for DFT/MD/MLIP/atomistic models; \`stats_meta_uq.md\` for Bayesian inference, MCMC, meta-analysis, survival/censoring, observational causal synthesis, sensitivity analysis, or formal UQ. Load every applicable pack; one pack never substitutes for another, and domain packs never override the general principles or the Two-Pass guardrails.

## 2. Mode routing

Choose exactly one primary mode from the user's task and the document's stage.

### Mode 1 — Proposal review / Ex-ante

Trigger when the user asks whether a research idea, hypothesis, proposal, planned calculation, or prospective project is scientifically sound or worth investing time/compute in.

- Review only scientific validity, falsifiability, methodological fit, feasibility, parameter independence, risk controls, and expected contribution ceiling.
- **Strictly skip all formatting, word-count limits, typography, layout, language polishing, reference-style, and journal-compliance comments.** Do not create an Editorial category in this mode.
- For DOCX, run \`docx_preflight.py --mode proposal\` when a DOCX source is supplied. Proposal mode is extraction/basic-count only; it must not trigger publication-format diagnostics.
- Deliver an ex-ante decision: proceed, proceed after specified scientific redesign, or do not proceed. State what result would stop the project.

### Mode 2 — Manuscript review / Ex-post

Trigger when the user asks for a pre-submission review, manuscript audit, journal-readiness review, or critical review of a completed paper.

- Run the unchanged mechanical preflight **before** Pass 1 for a DOCX main file.
- Treat the formal submission bundle as **Main + SI + optional Cover Letter**. When a Cover Letter is supplied, run \`--cover-letter\` and read \`extracted_cover_letter.md\`.
- Audit Abstract word/paragraph counts and \`abstract_boundary_warning\`; inspect extracted text to ensure Keywords, Introduction, Results, and body text were not swallowed into the Abstract. Classify each alert as true positive (TP), false positive (FP), or not assessable; record the FP root cause and corrected interpretation.
- Verify every anomaly against source text. JSON is a locator and consistency aid, not a scientific verdict; never repeat unverified counts or escalate an alert automatically.
- Conduct the Two-Pass workflow below before writing the final report. Pass 2 may then run two separate tracks: **Track A — Scientific review** and **Track B — Publication workmanship**.
- If no DOCX is supplied, review the provided source material and explicitly state that automated DOCX preflight was not run.

## 3. Mandatory Two-Pass Adversarial Review

**Both Mode 1 and Mode 2 must execute two physically separated passes. A one-step final report is prohibited.** The Pass 1 artifact must be written to disk before Pass 2 begins.

### Step 1 — Mechanical preflight and self-audit

Run the existing \`scripts/docx_preflight.py\` before deep review whenever a DOCX source is supplied:

- Mode 1: \`python scripts/docx_preflight.py --mode proposal --main <proposal.docx> [--out-dir <dir>]\`.
- Mode 2: \`python scripts/docx_preflight.py --mode manuscript --main <main.docx> [--si <si.docx>] [--cover-letter <cover-letter.docx>] [--out-dir <dir>]\`.

For Mode 2, verify the extracted text and JSON, classify alerts as TP / FP / not assessable, and record each FP root cause. For Mode 1, use extraction/basic counts only and record publication-format checks as not run by design. If the input is not DOCX, record \`preflight: not run — no DOCX source supplied\`; do not fabricate a preflight result.

**Stability lock:** \`scripts/docx_preflight.py\` is a stable, out-of-scope component for this review-workflow refactor. Do not edit it to make the Two-Pass process work.

### Step 2 — Pass 1: red-team physics, mathematics, and contribution-ceiling dissection

Load \`references/pass1_deep_audit.md\` and every applicable domain pack. Generate and save a **filled review-specific artifact named exactly \`pass1_deep_audit.md\`** in the review work directory. The repository reference file is the template; the filled artifact is the mandatory per-review deliverable.

Complete all four forced-artifact interrogations:

1. **Physics & Math Ledger:** equations/scales, conservation and boundary closure, omitted physical/statistical terms, order-of-magnitude impact, and internal data contradictions.
2. **L1 Betting Ticket Test:** ex-ante prediction versus post-hoc explanation, externally measurable observable and condition window, exact falsification condition, and a 1–2 item Minimum-Cost Bet when L1 is Hollow.
3. **L2 Stranger-Takeaway Test:** answer all three mandatory questions—zero-retuning portability, overfit/circularity/independent holdout or negative controls, and quantitative failure boundary.
4. **L3 Steelman Rival Test:** construct the strongest alternative explanation and decide whether discriminating evidence actually eliminates it.

**Pass 1 prohibition:** do not discuss formatting, layout, reference style, grammar/language polishing, Title/Abstract/Conclusion/Cover Letter wording strength, or any other over-claiming issue. Do not write the final recommendation or severity-graded report in Pass 1. It is a scientific dissection, not an editorial review.

For Mode 1, assess the *expected ceiling if the proposed work succeeds* and whether the design pre-registers a falsifiable bet, transferable criterion, and rival-discriminating analysis. Mark unperformed work Planned / Unknown / Not assessable. For Mode 2, audit actual Main + SI evidence and distinguish a true prior prediction from an explanation of an already known result.

**Pass 1 completion is a hard gate.** All four tables must be filled (or explicitly marked None identified / Not assessable with reason); do not proceed to Pass 2 with blank tables. If an omitted term cannot flip the core conclusion at a defensible scale, label it \`Non-flipping\`.

### Step 3 — Pass 2: chief-editor synthesis and final report

Read the saved review-specific \`pass1_deep_audit.md\` and the Step 1 preflight artifact/self-audit. Then load the matching \`references/mode1_proposal_rubric.md\` or \`references/mode2_manuscript_rubric.md\`, and \`references/output_templates.md\`. Write the final report using the appropriate template.

**Source-of-truth lock:** every **Blocker** and **Scientific Major** must trace to a specific Pass 1 finding (table and row). Pass 1 is the only legal source for those severities. A mechanical preflight alert, stylistic preference, generic robustness prompt, or wording overreach cannot independently create a Blocker/Scientific Major. A \`Non-flipping\` item is ineligible for Major. If Pass 1 did not establish a quantitative flip path, keep the point Minor or state it as an open question.

Pass 2 alone may consolidate manuscript scope/wording issues and perform the Mode 2 publication-workmanship track. That second track must not retroactively contaminate Pass 1.

## 4. Hard Guardrails — non-negotiable

### 4.1 No author-performed-experiment demand

Never require a theory/computation author to conduct experimental validation as a condition for acceptance. Instead ask for a falsifiable, externally testable package: a quantitative observable, the material/system and condition window, an expected direction or numerical range, and a criterion that would disconfirm the claim. Experimental feasibility may be discussed as external validation, not as work the theoretical author must perform.

### 4.2 Evidence before criticism

Every reported defect must begin with a locator: section/subsection, \`[P###]\` paragraph index when available, figure/table/equation identifier, and a short original-language quotation. If no paragraph ID exists, give the closest precise locator. If the location cannot be established, do not present the point as a document-specific defect; label it as an open question.

### 4.3 Mandatory severity taxonomy

- **Blocker:** fatal scientific or logical defect; if unresolved, the proposal is not viable or the manuscript's central claim cannot stand.
- **Major / Scientific Major:** substantial gap that materially weakens a central conclusion or requires significant redesign/analysis. It must have a quantified, plausible path to flipping a core ranking, causal interpretation, or qualitative conclusion.
- **Minor:** bounded improvement that does not overturn the central result. All \`Non-flipping\` robustness suggestions remain Minor at most.
- **Editorial:** formatting, structure, consistency, or expression issue; **Mode 2 only**. Editorial issues cannot be counted as Scientific Major.

Every issue receives exactly one primary severity. Do not inflate Minor items to create an impressive-looking review.

### 4.4 Dual-path correction for Blocker/Major

Each Blocker and Major must contain both routes:

- **Path A — Add evidence:** specify the exact benchmark, control calculation, convergence test, sensitivity analysis, alternative model, or independent validation needed; define what should be compared and what result would support robustness.
- **Path B — Narrow the claim:** provide replacement wording or an exact boundary for the claim (systems, conditions, assumptions, and excluded regimes) that is defensible without the added evidence.
- **Ceiling Cost (mandatory line under every Path B):** state the resulting L1/L2/L3 contribution tier after narrowing without core evidence. Explicitly say whether the work falls to L4 or which contribution dimension is lost. “Novelty may be reduced” is not sufficient.

Minor and Editorial items may use a single direct correction.

## 5. Anti-Boilerplate Guardrails — hard locks

### 5.1 Magnitude-to-Flip Rule

Do not promote generic “missing k-point/cutoff convergence”, “missing three independent MD trajectories”, “too few operating conditions”, or similar conventional robustness requests to Major without showing how a plausible error/omitted contribution reaches the scale needed to reverse the core ranking or qualitative conclusion.

For every candidate Major, state: **(i)** the affected observable/ranking, **(ii)** current effect size or separation, **(iii)** plausible magnitude/range of the error or omitted term, and **(iv)** the explicit path by which it changes the conclusion. If it cannot flip the conclusion, label it \`Non-flipping\` in Pass 1 and classify it Minor in Pass 2. If magnitude is unknown, it is Not assessable—not an automatic Major.

### 5.2 Claim-Scope Consolidation Cap

All manuscript wording/scope concerns spanning Title, Abstract, Main Text, Conclusion, and Cover Letter must be consolidated into **at most one** \`Claim-Scope Calibration\` issue. List every relevant location and provide one consistent calibration rule/replacement scope.

Do not split one broad-claim problem into multiple Scientific Major items to fill a quota. A genuine physical or inferential defect may independently qualify only if Pass 1 demonstrates that defect apart from the prose; the language issue itself remains in the single consolidated item and does not consume a Scientific Major slot.

### 5.3 Path B Ceiling Cost Disclosure

Every Blocker/Major Path B must include a distinct \`Ceiling Cost:\` line, explicitly naming the contribution tier retained or lost after narrowing without new core evidence (for example, L3 → L4, L1 retained but L2 lost, or highest defensible contribution becomes L4). The disclosure is mandatory even when the author-facing narrowing is straightforward.

## 6. Review sequence and decision rules

Apply the sequence in \`references/core_principles.md\` without reordering **within Pass 2**:

1. **Gate 1 — Claim localization:** identify the paper's actual central claims and their scope.
2. **Gate 2 — Technical credibility:** check model, method, numerical, sampling, and uncertainty reliability.
3. **Gate 3 — Closed reasoning chain:** test whether evidence supports each inference and whether alternatives/counterexamples are handled.
4. **Gate 4 — Contribution rating:** independently rate L1–L4 using the completed Pass 1 betting, stranger-takeaway, and rival tests.

Gate 1–3 are the validity floor. Gate 4 is the contribution ceiling. Gate 4 cannot compensate for a failed Gate 1–3. A Gate 1–3 \`Conditional\` requires a concrete condition and closure test; \`Fail\` means the central claim does not survive as written.

## 7. Mode-specific execution in Pass 2

### Mode 1 — proposal synthesis

Use \`references/mode1_proposal_rubric.md\`. Assess:

1. Is the question real and bounded? Is the hypothesis clear, non-circular, and falsifiable?
2. Is method error materially smaller than the effect to be resolved? Are benchmarks and convergence gates planned around flip thresholds?
3. Are inputs independently fixed? Is there holdout/forward prediction, a negative control, and an explicit stop-loss?
4. What is the expected ceiling separately on L1, L2, and L3, based on the Pass 1 tests?

Mode 1 must include a **Stop-loss risk list**, **Must-fix before compute**, and a **Ceiling Upgrade Roadmap**. Do not add publication-workmanship or format feedback. Any Path B must disclose Ceiling Cost.

### Mode 2 — manuscript synthesis

Use \`references/mode2_manuscript_rubric.md\`. The reviewed package is **Main + SI + optional Cover Letter**.

**Track A — scientific gates:** decompose claims; align scope with evidence; audit convergence and self-criticism; quantify simplification/omission impact; include serious counterexamples; distinguish explanation of known behavior from prediction of unknown behavior; rate actual L1–L4 contribution using Pass 1.

**Track B — publication workmanship:** review narrative closure, main-text/SI integrity, figure/table self-containment, and reference/format compliance. Editorial items belong only here. Consolidate all wording/scope overreach in the single \`Claim-Scope Calibration\` item; never convert phrasing alone into Scientific Major.

The report must include a claim-evidence alignment table and a mechanical-preflight anomaly summary that directly reflects the JSON output. A preflight warning is not automatically a scientific Blocker.

## 8. Positive calibration and SI reading strategy

**Zero-Blocker validity:** a scientifically sound paper may legitimately receive zero Blockers (and zero Major issues). Never promote a Minor item, preference, or speculative extension to Major merely to appear demanding. Report evidence-based Core Strengths. Distinguish author-acknowledged limitations/future directions from reviewer-required changes; a limitation is a defect only when it directly undermines the central claim, invalidates the inference, or makes the stated scientific scope unsupported.

**Long SI:** first scan the SI table of contents and complete figure/table inventory. Then deep-read sections cited by the Main, plus methods, convergence/error-budget, sampling, statistics/UQ, and validation sections. Follow relevant cross-references; avoid an unstructured linear read that risks context truncation.

## 9. Citation and evidence discipline

- Do not invent paragraph numbers, quotations, figure labels, data, reference metadata, or a paper's intended scope.
- Use the source document's own labels and preserve the original wording in short quotations.
- Separate facts observed in the document, reviewer inference, and recommended action.
- For every claim-scope issue, state actual computed systems/conditions and all locations where the broader scope appears.
- When a calculation is missing, specify the quantitative check needed; do not imply that an experiment by the author is required.
- Every Blocker/Major in Pass 2 must cite its Pass 1 table/row and source-document locator.

## 10. Required report format

Use the matching report in \`references/output_templates.md\`. At the top provide:

- Gate 1–3 status matrix (\`Pass\` / \`Conditional\` / \`Fail\`) with a one-line reason for each.
- L1 / L2 / L3 ceiling inspection with the substantive result from each Pass 1 interrogation—not only an Absent/Partial/Yes label.
- Gate 4 actual/expected contribution vector and the highest defensible tier.
- Overall decision and the decisive reason.

Physically separate \`Core Scientific Issues (Blocker / Major)\` from the single consolidated \`Claim-Scope Calibration\` section. Every Core Scientific Blocker/Major must cite Pass 1 and include Path A, Path B, and Ceiling Cost. Include a practical \`Ceiling Upgrade Roadmap\` identifying the nearest of L1/L2/L3 and 1–2 highest-value decisive calculations/analyses. Keep strengths specific and evidence-based. End with the smallest set of changes that would alter the decision.
