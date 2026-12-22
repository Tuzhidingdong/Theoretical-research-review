# Structured Review Report Templates — Two-Pass v2.0

Replace every prompt with verified evidence. Do not leave mandatory fields blank. Every document-specific defect must include an exact location and short source quotation. Every Blocker/Major must cite the filled review-specific \`pass1_deep_audit.md\` table and row; Pass 1 is the only legal source for scientific Blocker/Major findings.

**Required order:** Step 1 preflight/self-audit → Pass 1 saved \`pass1_deep_audit.md\` → Pass 2 report. The repository's \`references/pass1_deep_audit.md\` is the protocol template, not a substitute for the completed per-review artifact.

---

# Template A — Mode 1 Proposal Review (Ex-ante)

## 0. Two-Pass provenance

| Required artifact | Location / status |
|---|---|
| Step 1 DOCX preflight | [Command, output path, or \`Not run — no DOCX supplied\`] |
| Preflight self-audit | [TP / FP / not assessable; FP root causes; proposal-format checks remain not run by design] |
| Filled Pass 1 artifact | [Path to review-specific \`pass1_deep_audit.md\`] |
| Domain packs loaded | [Exact list; explain any combined methods] |

## 1. Top-level decision card

| Item | Status / rating | Evidence-based reason |
|---|---|---|
| Gate 1 — Claim and hypothesis localization | Pass / Conditional / Fail | [Question, hypothesis, observable, falsification boundary] |
| Gate 2 — Technical credibility and compute fitness | Pass / Conditional / Fail | [Method-to-signal ratio, benchmark, convergence/error flip threshold, uncertainty] |
| Gate 3 — Reasoning closure and anti-circularity | Pass / Conditional / Fail | [Independent parameters, validation design, counterexamples, kill criterion] |
| Gate 4 — Expected contribution ceiling | [Highest plausible L1/L2/L3/L4] | [Substantive Pass 1 result for each of L1, L2, L3; why this is the highest defensible tier] |
| Overall decision | Proceed / Redesign before compute / Do not proceed as proposed | [Decisive reason and condition for changing the decision] |

## 2. L1 / L2 / L3 ceiling interrogation summary

Do not use only \`Absent / Partial / Yes\` labels. Summarize the actual Pass 1 tests.

| Parallel dimension | Pass 1 result | What the proposed project has actually designed | Critical missing element / ceiling boundary |
|---|---|---|---|
| **L1 — Betting Ticket** | Substantive / Hollow / Not assessable | [Named untested system/condition, predicted observable + unit + window, prior commitment, exact external falsifier; or explain why it is only a known-trend explanation] | [What makes the bet weak/non-falsifiable; for Hollow, quote the 1–2 Minimum-Cost Bets] |
| **L2 — Stranger Takeaway** | Substantive / Partial / Hollow / Not assessable | [Can another group use it without refitting? What holdout/negative case is planned? What quantitative failure boundary exists?] | [Which of the three forced questions is not satisfied and how to close it] |
| **L3 — Steelman Rival** | Eliminates Rival / Plausible Story Only / Not assessable | [Strongest competing mechanism and the planned calculation/observable that would make it fail] | [Why a mere consistency result would leave the rival alive] |
| **L4 — Confirmation baseline** | Yes / No | [Known result the project may reproduce] | [Increment beyond confirmation, if any] |

**Highest expected tier:** [L1/L2/L3/L4]. [Explain which parallel contribution route is nearest and why the design is/not capable of reaching it.]

## 3. Proposal reconstructed as a testable study

- **Research question:** [one sentence]
- **Falsifiable hypothesis:** [one sentence]
- **Target observable(s):** [quantity, unit, expected direction/range]
- **System and condition window:** [materials, structures, composition, environment, parameter range]
- **What would disconfirm it:** [quantitative result or threshold]
- **Independent parameter sources:** [provenance and what is fixed before seeing the target]
- **Calibration / validation split:** [holdout, blind system, forward prediction, or why unavailable]

## 4. Four pre-investment checks

| Check | Status | Evidence and diagnosis | Required scientific change |
|---|---|---|---|
| 1. Problem and hypothesis definition | Pass / Conditional / Fail | [Source locator + short quote] | [Bound hypothesis/observable] |
| 2. Method-to-signal ratio and compute audit | Pass / Conditional / Fail | [Expected method error vs target signal; potential rank/decision flip scale] | [Benchmark/convergence plan tied to the flip threshold] |
| 3. Variable decoupling and stop-loss | Pass / Conditional / Fail | [Parameter provenance, holdout, circularity, negative control] | [Independent validation/kill criterion] |
| 4. Expected contribution ceiling | L1 / L2 / L3 / L4 | [Pass 1 L1/L2/L3 results and ceiling] | [Specific design changes that raise the ceiling] |

## 5. Stop-loss risk list

| Risk | Trigger that falsifies/stops the project | Decision/action |
|---|---|---|
| [Risk] | [Numerical threshold, rank reversal, failed benchmark, or observable] | Stop / redesign / narrow scope |

## 6. Must-fix before compute

1. [Highest-priority scientific prerequisite and measurable completion condition]
2. [Independent benchmark, holdout, or parameter-source requirement]
3. [Convergence/sensitivity and staged compute gate, tied to a quantitative flip threshold]

## 7. Ceiling Upgrade Roadmap（天花板跃升路线图）

**Nearest contribution track:** [L1 / L2 / L3; explain using the Pass 1 result, not ambition.]

| Priority | Highest-value decisive calculation / analysis | Exact design and comparison | Decision-discriminating outcome | Contribution-tier lift if successful |
|---|---|---|---|---|
| 1 | [One calculation/analysis] | [Systems, settings, controls, observables, sample/holdout] | [Predicted outcomes under preferred vs rival hypothesis; acceptance/falsification threshold] | [e.g. L4 → L1 or L2 Partial → Substantive; explain why] |
| 2 (optional) | [Second only if independent and worthwhile] | [...] | [...] | [...] |

The roadmap must select only 1–2 highest-value actions. Do not recommend generic “more calculations” without a defined ceiling lift.

## 8. Core Scientific Issues (Blocker / Major)

Only include findings traceable to Pass 1 Physics & Math Ledger / L1 / L2 / L3 tables. A \`Non-flipping\` finding cannot appear here as Major. A generic robustness request with no quantified flip path is Minor at most.

| Severity | Source locator + short quote | Pass 1 table / row | Scientific problem and quantified flip path | Path A — Add evidence | Path B — Narrow claim | Ceiling Cost |
|---|---|---|---|---|---|---|
| Blocker / Major | [Section, paragraph [P###], Fig./Table/Eq.] | [Table 1–4, row ID] | [Observed fact; effect size; plausible error/omitted-term scale; exact ranking/causal/qualitative conclusion it can flip] | [Specific benchmark/control/convergence/sensitivity/alternative calculation + numerical pass criterion] | [Exact replacement claim boundary: systems, conditions, assumptions, excluded regimes] | **Ceiling Cost:** [State resulting L1/L2/L3 tier after narrowing without core evidence; explicitly say whether it falls to L4 or which dimension is lost] |

## 9. Other scientific improvements (Minor only)

| Location + quote | Pass 1 reference (if applicable) | Why it is non-flipping | Direct correction |
|---|---|---|---|
| [Precise locator] | [Table / row or N.A.] | [Why it cannot reverse core ordering or conclusion; identify as Non-flipping where relevant] | [Bounded improvement] |

## 10. Claim-Scope Calibration (Consolidated)

**Not applicable in Mode 1.** Proposal review has no Title/Abstract/Conclusion/Cover Letter language or publication-workmanship grading. Do not create a claim-wording issue.

---

# Template B — Mode 2 Manuscript Review (Ex-post)

## 0. Two-Pass provenance and decision snapshot

| Required artifact | Location / status |
|---|---|
| Step 1 preflight command | [Exact command and output directory] |
| Preflight self-audit | [Abstract boundary verification; TP/FP/not assessable; FP root causes] |
| Filled Pass 1 artifact | [Path to review-specific \`pass1_deep_audit.md\`] |
| Domain packs loaded | [Exact list; explain any combined methods] |

| Item | Status / rating | Evidence-based reason |
|---|---|---|
| Gate 1 — Claim and evidence-scope alignment | Pass / Conditional / Fail | [Actual scientific proposition vs studied systems/conditions] |
| Gate 2 — Technical credibility | Pass / Conditional / Fail | [Quantified numerical/sampling/model uncertainty and possible flip impact] |
| Gate 3 — Inference closure | Pass / Conditional / Fail | [Alternatives, counterexamples, known vs predicted] |
| Gate 4 — Actual contribution | [Highest substantiated L1/L2/L3/L4] | [Substantive outcomes of all three Pass 1 interrogations] |
| Scientific decision | Reject as written / Major scientific revision / Minor scientific revision / Scientifically sound | [Decisive Pass 1-grounded reason] |
| Publication-workmanship state | Ready / Conditional / Not ready | [Narrative, SI, figures, references, journal compliance] |

## 1. L1 / L2 / L3 contribution ceiling interrogation

Do not reduce this section to \`Absent / Partial / Yes\` labels. Report what the paper actually passes or fails in the four Pass 1 tables.

| Parallel dimension | Pass 1 result | Actual evidence and test outcome | Missing discriminator / boundary |
|---|---|---|---|
| **L1 — Betting Ticket** | Substantive / Hollow / Not assessable | [Specific prior prediction; untested system/condition; observable + unit + window; precise external falsifier; identify post-hoc explanations] | [Why the bet is not substantive; if Hollow, list 1–2 Minimum-Cost Bets] |
| **L2 — Stranger Takeaway** | Substantive / Partial / Hollow / Not assessable | [Directly answer: zero-retuning portability? independent holdout/negative control or n ≤ 5 circularity? quantitative failure boundary?] | [What prevents an independent group from taking it away unchanged] |
| **L3 — Steelman Rival** | Eliminates Rival / Plausible Story Only / Not assessable | [Name strongest rival that explains the same data; state the exact discriminating evidence and whether it kills the rival] | [If merely consistent, state why rival remains viable] |
| **L4 — Confirmation baseline** | Yes / No | [Known result/explanation being reproduced] | [Increment beyond confirmation] |

**Highest substantiated tier:** [L1/L2/L3/L4]. [Explain why that tier follows from Pass 1; do not award it from ambition or wording.]

## 2. Core Strengths

| Strength | Evidence locator | Why it matters |
|---|---|---|
| [Specific demonstrated scientific/methodological strength] | [Section / [P###] / Fig. / Table / Eq.] | [How it supports validity, reproducibility, or contribution] |

## 3. Claim–evidence alignment table (scientific substance)

| ID | Scientific proposition (short quote) | Actual system and condition boundary | Evidence source (section, paragraph, figure/table, calculation) | Scientific support | Required scientific correction |
|---|---|---|---|---|---|
| C1 | [Exact short quote] | [Systems / conditions / range] | [Section + [P###] + Fig./Table/Eq.] | Supported / Conditional / Unsupported | [Keep / qualify / narrow / add evidence] |

This table describes scientific support. All language-overreach observations across Title, Abstract, Main Text, Conclusion, and Cover Letter must be consolidated in Section 8 below.

## 4. Scientific gate findings

### Gate 1 — Claim localization and evidence domain

[Atomic scientific claims; actual system count, parameter windows, assumptions, observables; distinguish factual support from wording calibration.]

### Gate 2 — Technical credibility and Physics & Math Ledger

[Use Pass 1 Table 1 row IDs. State conservation/boundary closure; omitted effects; order-of-magnitude comparison with the effect size; data/subset/energy/mechanism/ranking contradictions. Explicitly mark Non-flipping items.]

### Gate 3 — Closed reasoning and rival hypotheses

[Use Pass 1 Table 4 row IDs. Trace evidence → inference → mechanism → conclusion. Explain the strongest alternative and exactly which discriminatory result eliminates it—or why the paper only has a plausible story.]

### Gate 4 — Actual contribution

| Dimension | Pass 1 result | Evidence of actual increment | Missing element / boundary |
|---|---|---|---|
| L1 — Falsifiable prediction | Substantive / Hollow / Not assessable | [Prediction + prior commitment + observable + condition window + falsifier] | [What prevents stronger rating] |
| L2 — Transferable criterion/method/concept | Substantive / Partial / Hollow / Not assessable | [Zero-retuning use by an independent group; validation and expiry boundary] | [What prevents stronger rating] |
| L3 — Mechanistic insight/field correction | Eliminates Rival / Plausible Story Only / Not assessable | [Strongest rival and discriminating evidence] | [What prevents stronger rating] |
| L4 — Reproduction/confirmation | Yes / No | [Known result being reconfirmed] | [Increment beyond confirmation] |

## 5. Mechanical preflight anomaly summary

| Script field / alert | Reported result | Source-text verification | Disposition (TP / FP / N.A.) | FP root cause | Review consequence |
|---|---|---|---|---|---|
| Main / Abstract words; figure/table/equation/reference counts | [JSON statistics] | Confirmed / Not confirmed / Not assessable | TP / FP / N.A. | [Parser/source-structure cause or N.A.] | [Consequence or none] |
| Figure first-citation order | [JSON issue(s)] | [Verify first occurrence] | TP / FP / N.A. | [Root cause or N.A.] | [Editorial fix / none] |
| Table first-citation order | [JSON issue(s)] | [Verify first occurrence] | TP / FP / N.A. | [Root cause or N.A.] | [Editorial fix / none] |
| Main-to-SI missing labels | [JSON missing_in_si] | [Check SI labels and content] | TP / FP / N.A. | [Root cause or N.A.] | [Repair SI/callout or none] |
| Orphan SI labels | [JSON orphan_in_si] | [Check SI labels and content] | TP / FP / N.A. | [Root cause or N.A.] | [Cite/remove or none] |
| Duplicate DOI / suspected duplicate references | [JSON fields] | [Inspect reference entries] | TP / FP / N.A. | [Root cause or N.A.] | [Deduplicate/verify or none] |
| Abstract key-number prompts | [JSON numeric_consistency] | [Compare meaning, units, conditions, rounding] | TP / FP / N.A. | [Root cause or N.A.] | [Correct discrepancy or document equivalence] |

A mechanical alert alone cannot create a scientific Blocker/Major. Scientific severity must be sourced from Pass 1.

## 5A. External Literature & Quantitative Evidence Summary（必填）

This section is the evidence-provenance anchor for all L1/L2/L3 judgments and quantitative Core Scientific Issues. Copy actual values from the generated Markdown/JSON artifacts; do not leave generic descriptions.

| Evidence item | Actual execution / result |
|---|---|
| Step 2 prior-art queries (1–2) | [Paste each exact query string; identify which claimed L1 prediction or L2 descriptor it tests.] |
| Step 2 rival queries (2–3) | [Paste each exact system-specific mechanism/counter-example query.] |
| Key prior-art precedents | [For each decisive result: real DOI, year, title, venue, cited-by count, relevant abstract evidence, and whether it anticipates or differs from the manuscript claim.] |
| Key L3 competitors (1–2 papers) | [Real DOI + year + title; state the competing mechanism and the manuscript's discriminating evidence or remaining gap.] |
| Citation Audit | [Total DOI / resolved / unresolved; list each unresolved DOI and each title/abstract-to-context mismatch with manuscript paragraph/location and disposition.] |
| Quantitative table scan | [Main/SI table count; relevant table IDs; n; `small_n_warning`; numeric units; `min_gap`; DFT error-scale flags; missing extracted files.] |
| Quantitative calculations | [For each 2–3+ check: ID/type, exact manuscript inputs, exact outputs and units. Include the `dof_overfit_check` dof, risk_level and risk_reasons when applicable.] |
| External network status | [Completed / Offline. Offline is valid only when the environment was explicitly confirmed to have no external network access; state that external literature verification was not executed.] |

**Decision linkage (mandatory):** L1/L2 must state whether same-class prior art exists and cite DOI/year; L3 must cite 1–2 retrieved rival papers with DOI/year; Core Scientific Issues must quote exact numeric outputs (e.g. mole fraction, barrier ceiling eV, `j_lim`, `min_gap`, n, dof). If a required output is absent or unresolved, mark the affected conclusion Not assessable and record the blocker. Never substitute invented values or references.


## 6. Track B — Publication workmanship (Mode 2 only)

### Narrative logic and structure

[Promises opened and closed; Abstract–Introduction–Results–Discussion–Conclusion consistency; section flow and expression.]

### Main text and SI

[Missing/duplicate/contradictory material; figure/table/section SI cross-reference integrity; semantic verification.]

### Figures and tables

[Caption self-containment, panels, atom colors, coordinate axes, units, errors, sample size N, citation order and visual readability where rendered pages are available.]

### References and journal compliance

[Reference order/duplicates/DOIs/style; target-journal limits and declarations where applicable. Do not claim metadata validation unless independently checked.]

### Cover Letter consistency

[When supplied: compare against actual manuscript evidence and include all claim-scope overreach locations in the single consolidated item in Section 8. When absent: Not applicable.]

## 7. Core Scientific Issues (Blocker / Major)

**Admission rule:** only issues independently established in Pass 1 Tables 1–4 may appear here. Cite exact Pass 1 table/row and source-document location. Every row must show a quantitative flip path. A \`Non-flipping\` or merely generic robustness item is ineligible.

| Severity | Location citation + short quote | Pass 1 table / row | Scientific consequence and quantified flip path | Path A — Add evidence | Path B — Narrow claim | Ceiling Cost |
|---|---|---|---|---|---|---|
| Blocker / Major | [Section, paragraph [P###], Fig./Table/Eq.] | [Table 1–4, row ID] | [Observable/ranking; current separation; plausible omitted-term/error scale; exact path to flip the core conclusion] | [Specific benchmark/control/convergence/sensitivity/alternative calculation + acceptance threshold] | [Exact claim boundary and replacement formulation: systems, conditions, assumptions, excluded regimes] | **Ceiling Cost:** [Which L1/L2/L3 contribution is lost/retained after narrowing without core evidence; explicitly state if the manuscript falls to L4] |

## 8. Claim-Scope Calibration (Consolidated) — one issue maximum

**All Title / Abstract / Main Text / Conclusion / Cover Letter wording or scope overreach must be listed here and nowhere else as a wording issue. Do not split it into multiple Scientific Major items.**

| Consolidated issue | All affected locations + short quotes | Actual evidence boundary | One unified calibration rule / replacement scope |
|---|---|---|---|
| Claim-Scope Calibration | [List every affected location across Title, Abstract, Main Text, Conclusion and Cover Letter; one row per location inside this single consolidated item] | [Actual systems, conditions, observable ranges, assumptions and evidence] | [One consistent corrected scope/wording to apply across the full submission package] |

This is a consolidated scope/editorial calibration item, **not a Scientific Major** and does not consume a Major slot. A separate underlying scientific defect may appear in Section 7 only when it has its own Pass 1 finding independent of wording.

## 9. Other scientific improvements (Minor only)

| Location + quote | Pass 1 reference | Why it is non-flipping / bounded | Direct correction |
|---|---|---|---|
| [Precise locator] | [Table / row or N.A.] | [Cannot reverse central ranking/causal/qualitative conclusion; mark Non-flipping where appropriate] | [Targeted improvement] |

## 10. Editorial issues (Mode 2 only)

| Location / object ID | Presentation or compliance issue | Direct editorial correction |
|---|---|---|
| [Precise locator] | [Format, structure, figure/table, references, or journal-compliance issue] | [Direct fix; no scientific evidence demand] |

## 11. Ceiling Upgrade Roadmap（天花板跃升路线图）

**Nearest contribution track:** [L1 / L2 / L3, based on the actual Pass 1 results; explain why this route is closer than the other two.]

| Priority | Highest-value decisive calculation / analysis | Exact design and comparison | Discriminating outcome / acceptance threshold | Why this is highest value | Contribution-tier lift if successful |
|---|---|---|---|---|---|
| 1 | [One calculation/analysis] | [Systems, settings, controls, observables, holdout/rival comparison] | [Result under preferred vs alternative explanation; numerical threshold] | [Cost, feasibility, and decision leverage] | [e.g. L4 → L3, L2 Partial → Substantive; explain the mechanism of lift] |
| 2 (optional) | [Second independent high-value action] | [...] | [...] | [...] | [...] |

Only 1–2 decisive actions. The roadmap must say how a successful result would raise the article by one contribution tier; generic “more calculations” is insufficient.

## 12. Minimal revision set that changes the decision

1. [Decision-critical scientific action, linked to Pass 1 table/row]
2. [Second scientific action, if needed, linked to Pass 1]
3. [Consolidated Claim-Scope Calibration and/or publication-workmanship action, clearly separated]
