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

## 3. Mandatory four-step code-evidence pipeline (Mode 2)

**Completed-manuscript reviews must execute these four steps in order.** The two-pass scientific review remains a hard gate inside Step 4: finish and save the review-specific Pass 1 artifact before writing the Pass 2 report. Do not replace code outputs with narrative estimates. Mode 1 remains an ex-ante proposal review and must not fabricate manuscript tables or results.

### Step 1 — DOCX extraction and mechanical preflight

Run the existing script before scientific review:

~~~bash
python scripts/docx_preflight.py --mode manuscript --main <main.docx> --si <si.docx> --cover-letter <cover-letter.docx> --out-dir <review-dir>/preflight
~~~

Omit `--si` or `--cover-letter` only when that package item was not supplied. The preflight directory must contain `extracted_main.md`, `preflight_report.json`, and, when supplied, `extracted_si.md` and `extracted_cover_letter.md`. Read the extracted content and report. Verify the Abstract boundary and classify each mechanical alert as TP / FP / not assessable, recording every FP root cause. Treat preflight output as a locator and consistency aid, never as a scientific verdict.

**Stability lock:** `scripts/docx_preflight.py` is unchanged and out of scope. If no DOCX is supplied, state that preflight was not run; do not claim these artifacts exist.

### Step 2 — External literature grounding (mandatory)

Before evaluating novelty or mechanisms, abstract the manuscript's actual claims and construct targeted searches:

- **1–2 `--prior-art-query` values:** search for field precedents of the authors' claimed L1 prediction or L2 criterion/descriptor. Include the actual system, physical concept, and descriptor/prediction rather than a broad topic alone.
- **2–3 `--rival-query` values:** search the same system for real, competing mechanisms and counter-examples. Include the material/system and the alternative pathway or rate-/potential-/structure-determining mechanism.

Run the tool with one flag per query:

~~~bash
python scripts/lit_grounding.py --preflight-dir <review-dir>/preflight --prior-art-query "<L1/L2 prior-art query 1>" --prior-art-query "<optional prior-art query 2>" --rival-query "<system-specific rival mechanism 1>" --rival-query "<system-specific rival mechanism 2>" --rival-query "<optional rival mechanism 3>" --out-dir <review-dir>/evidence
~~~

The command must produce `literature_evidence.json` and `literature_evidence.md`. Inspect actual returned titles, abstracts, DOI, year, venue, citation counts, and API status. Search results are discovery evidence; do not infer that a paper supports a claim from its title alone.

`--offline` is permitted **only when the execution environment is explicitly confirmed to have no external network access**. In that case, rerun with `--offline`, and state prominently in the report that external literature verification was not executed. Do not use offline mode as a convenience or hide failed APIs as a completed literature audit.

### Step 3 — Table scan and quantitative / physical-scale audit (mandatory)

First scan all extracted Main and SI Markdown tables:

~~~bash
python scripts/quant_audit.py scan --preflight-dir <review-dir>/preflight --out-dir <review-dir>/evidence
~~~

This writes `quant_tables.json` and `quant_tables.md`. Inspect every table, especially `small_n_warning`, numeric-column `n`, units, `min_gap`, and any DFT error-scale flag. Record missing Main/SI inputs rather than silently treating them as empty evidence.

Then author `<review-dir>/checks.json` from the manuscript's **actual** parameters and run:

~~~bash
python scripts/quant_audit.py calc --checks-json <review-dir>/checks.json --out-dir <review-dir>/evidence
~~~

This writes `quant_checks.json` and `quant_checks.md`. Include at least **2–3 checks** directly tied to the central assumptions. Select only applicable calculators and supply their manuscript-derived inputs:

- `boltzmann`: `delta_e`, `delta_e_unit`, `temperature_k`
- `md_barrier_ceiling`: `time_ps`, `temperature_k`
- `henderson_hasselbalch`: `ph`, `pka_list`, and the chemically justified `species_type` / `neutral_state_index`
- `transport_timescale`: `D_m2_s` plus relevant `L_m` and/or `t_s`; include `j_A_m2`, `c_mol_m3`, and `z` when assessing a limiting current
- `dof_overfit_check`: `n_samples`, `n_params`, `n_holdout`, `n_negative`

Never invent missing pH, pKa, diffusion coefficients, lengths, sampling times, error bars, or independent sample counts. Mark unavailable inputs as not assessable and explain the missing measurement/source. `quant_tables.md` supplies table warnings and gaps; `dof_overfit_check` is a calculator result and must be read from `quant_checks.md`.

### Step 4 — Evidence-grounded L1/L2/L3 adjudication and report

Complete the review-specific `pass1_deep_audit.md` using the Step 1–3 outputs, save it to disk, then write the final report from `references/output_templates.md`.

**External & Quantitative Grounding Rule — hard constraint**

- **L1 (falsifiable prediction) and L2 (transferable criterion):** compare the claimed prediction/descriptor against actual prior-art results in `literature_evidence.md`. State whether a same-class precedent exists, identify its real DOI and year, and explain the substantive difference (or absence of one). Evaluate overfit/circularity with table-level `small_n_warning` / `min_gap` evidence in `quant_tables.md` and the actual `dof_overfit_check` result in `quant_checks.md`.
- **L3 (mechanistic insight / correction):** cite at least **1–2 real competing papers** found by the rival queries, with DOI and year. State the competing mechanism and whether the manuscript's discriminating evidence excludes it. Do not invent a steelman rival from general LLM knowledge when retrieved competitors exist. If no result has a verified DOI or enough metadata, state that the rival grounding is not verified and do not fabricate a citation.
- **Core Scientific Issues:** whenever discussing energy error bands, sampling duration, protonation state, omitted transport, or small-sample risk, quote exact numeric results from `quant_checks.md` / `quant_tables.md` (for example mole fraction, barrier ceiling in eV, `j_lim`, `min_gap`, `n`, or degrees of freedom). Do not replace computed values with “roughly”, “possibly large”, or other unsupported estimates.
- **Citation Audit:** inspect every DOI row in `literature_evidence.md`. If title/abstract metadata does not match the manuscript's citation context, or a DOI remains unresolved, record the exact DOI, manuscript paragraph/location, lookup status, and mismatch/unresolved disposition in the report.

**Two-pass gate inside Step 4**

1. **Pass 1 — scientific dissection:** load `references/pass1_deep_audit.md` and all applicable domain packs. Complete the Physics & Math Ledger, L1 Betting Ticket, L2 Stranger-Takeaway, and L3 Steelman Rival tables. Each scientific finding must identify its manuscript locator and, where applicable, the literature DOI/year and quantitative output ID/value. Mark unperformed proposal work Planned / Unknown / Not assessable. Label findings `Non-flipping` when they cannot reverse the core conclusion. Save the completed artifact named exactly `pass1_deep_audit.md` in the review work directory.
2. **Pass 2 — chief-editor synthesis:** read the saved Pass 1 artifact and all Step 1–3 outputs before loading the matching mode rubric and `references/output_templates.md`. Every Blocker / Scientific Major must cite a Pass 1 table row and show a quantified path to flipping the core result. Preflight alerts, literature search hits, or calculated warnings alone cannot create a Major.

A review cannot skip any script, substitute a generic prompt for a required output, or write the final report before the evidence artifacts and Pass 1 file are saved. If any step cannot execute, report the exact blocker and mark affected conclusions Not assessable.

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
