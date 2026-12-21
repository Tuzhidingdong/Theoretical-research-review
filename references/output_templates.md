# Structured Review Report Templates

Replace prompts with verified evidence. Every document-specific defect must include an exact location and short source quotation. Do not invent paragraph IDs or quotations.

# Template A — Mode 1 Proposal Review (Ex-ante)

## 1. Top-level decision card

| Item | Status / rating | Evidence-based reason |
|---|---|---|
| Gate 1 — Claim and hypothesis localization | Pass / Conditional / Fail | [Question, hypothesis, observable, falsification boundary] |
| Gate 2 — Technical credibility and compute fitness | Pass / Conditional / Fail | [Method-to-signal ratio, benchmark, convergence, uncertainty] |
| Gate 3 — Reasoning closure and anti-circularity | Pass / Conditional / Fail | [Independent parameters, validation design, counterexamples, kill criterion] |
| Gate 4 — Contribution ceiling | L1 / L2 / L3 / L4 | [Rate L1/L2/L3 Strong/Partial/Absent; L4 Yes/No; highest substantiated tier] |
| Overall decision | Proceed / Redesign before compute / Do not proceed as proposed | [Decisive reason and condition for changing the decision] |

## Core Strengths

| Strength | Evidence locator | Why it matters |
|---|---|---|
| [Specific scientific/methodological strength] | [Section / [P###] / Fig. / Table / Eq.] | [How it supports validity, reproducibility, or contribution] |

## 2. Proposal reconstructed as a testable study

- **Research question:** [one sentence]
- **Falsifiable hypothesis:** [one sentence]
- **Target observable(s):** [quantity, unit, expected direction/range]
- **System and condition window:** [materials, structures, composition, environment, parameter range]
- **What would disconfirm it:** [quantitative result or threshold]

## 3. Four pre-investment checks

| Check | Status | Evidence and diagnosis | Required scientific change |
|---|---|---|---|
| 1. Problem and hypothesis definition | Pass / Conditional / Fail | [Source locator + short quote] | [Bound hypothesis/observable] |
| 2. Method-to-signal ratio and compute audit | Pass / Conditional / Fail | [Expected method error vs target signal] | [Benchmark/convergence plan] |
| 3. Variable decoupling and stop-loss | Pass / Conditional / Fail | [Parameter provenance, holdout, circularity] | [Independent validation/kill criterion] |
| 4. Expected contribution ceiling | L1 / L2 / L3 / L4 | [What successful execution could establish] | [Why compute is or is not justified] |

## 4. Stop-loss risk list

| Risk | Trigger that falsifies/stops the project | Decision/action |
|---|---|---|
| [Risk] | [Numerical threshold, rank reversal, failed benchmark, or observable] | Stop / redesign / narrow scope |

## 5. Must-fix before compute

1. [Highest-priority scientific prerequisite and measurable completion condition]
2. [Independent benchmark or parameter-source requirement]
3. [Convergence/sensitivity and staged compute gate]

## 6. Severity-graded issues

| Severity | Location citation | Problem analysis | Path A — Add evidence | Path B — Narrow claim |
|---|---|---|---|---|
| Blocker / Major | [Section, paragraph [P###], figure/table/equation, short quote] | [Why this breaks the proposal] | [Specific benchmark/control/convergence/sensitivity calculation and pass criterion] | [Exact system/condition/claim boundary defensible without new computation] |
| Minor | [Precise locator + quote] | [Local issue] | — | [Direct correction] |

> Mode 1 contains no formatting, word-count, layout, language-polishing, or reference-style section.

# Template B — Mode 2 Manuscript Review (Ex-post)

## 1. Top-level decision card

| Item | Status / rating | Evidence-based reason |
|---|---|---|
| Gate 1 — Claim and evidence-scope alignment | Pass / Conditional / Fail | [Abstract/Conclusion claim breadth vs studied systems] |
| Gate 2 — Technical credibility | Pass / Conditional / Fail | [Convergence, benchmarks, uncertainty, model limitations] |
| Gate 3 — Inference closure | Pass / Conditional / Fail | [Alternatives, counterexamples, known vs predicted] |
| Gate 4 — Actual contribution | L1 / L2 / L3 / L4 | [L1/L2/L3 Strong/Partial/Absent; L4 Yes/No; highest substantiated tier] |
| Scientific decision | Reject as written / Major scientific revision / Minor scientific revision / Scientifically sound | [Decisive reason] |
| Publication-workmanship state | Ready / Conditional / Not ready | [Narrative, SI, figures, references, journal compliance] |

## Core Strengths

| Strength | Evidence locator | Why it matters |
|---|---|---|
| [Specific demonstrated strength] | [Section / [P###] / Fig. / Table / Eq.] | [How it supports the claim or improves reliability] |

## 2. Claim–evidence alignment table

| ID | Abstract / Conclusion claim (short quote) | Actual system and condition boundary | Evidence source (section, paragraph, figure/table, calculation) | Scope overreach? | Required correction |
|---|---|---|---|---|---|
| C1 | [Exact short quote] | [Systems / conditions / range] | [Section + [P###] + Fig./Table/Eq.] | No / Conditional / Yes | [Keep / qualify / narrow / add evidence] |

## 3. Scientific gate findings

### Gate 1 — Claim localization
[Atomic claims; scope mismatch; central claim status.]

### Gate 2 — Technical credibility
[Convergence, method-error budget, sampling, parameter provenance, uncertainty, model audit.]

### Gate 3 — Reasoning chain
[Evidence → inference → mechanism → conclusion; omitted effects; alternatives/counterexamples; falsifiability; known explanation vs novel prediction.]

### Gate 4 — Contribution rating

| Dimension | Rating | Evidence of actual increment | Missing element / boundary |
|---|---|---|---|
| L1 — Falsifiable prediction | Strong / Partial / Absent | [Prediction + observable + condition window + disconfirmation] | [What prevents stronger rating] |
| L2 — Transferable criterion/method/concept | Strong / Partial / Absent | [Reusable artifact and transfer domain] | [What prevents stronger rating] |
| L3 — Mechanistic insight/field correction | Strong / Partial / Absent | [Causal discrimination/correction] | [What prevents stronger rating] |
| L4 — Reproduction/confirmation | Yes / No | [Known result being reconfirmed] | [Increment beyond confirmation] |

**Highest substantiated tier:** [L1/L2/L3/L4 and rationale]

## 4. Mechanical preflight anomaly summary

| Script field / alert | Reported result | Source-text verification | Disposition (TP / FP) | FP Root Cause | Review consequence |
|---|---|---|---|
| Main / Abstract words; figure/table/equation/reference counts | [JSON statistics] | Confirmed / Not confirmed / Not assessable | TP / FP / N.A. | [Parser/source-structure cause or N.A.] | [Consequence or none] |
| Figure first-citation order | [JSON issue(s)] | [Verify first occurrence] | TP / FP / N.A. | [Root cause or N.A.] | [Editorial fix / none] |
| Table first-citation order | [JSON issue(s)] | [Verify first occurrence] | TP / FP / N.A. | [Root cause or N.A.] | [Editorial fix / none] |
| Main-to-SI missing labels | [JSON missing_in_si] | [Check SI labels and content] | TP / FP / N.A. | [Root cause or N.A.] | [Repair SI/callout or none] |
| Orphan SI labels | [JSON orphan_in_si] | [Check truly uncited] | TP / FP / N.A. | [Root cause or N.A.] | [Cite/remove or none] |
| Duplicate DOI / suspected duplicate references | [JSON fields] | [Inspect reference entries] | TP / FP / N.A. | [Root cause or N.A.] | [Deduplicate/verify or none] |
| Abstract key-number prompts | [JSON numeric_consistency] | [Compare meaning, units, conditions, rounding] | TP / FP / N.A. | [Root cause or N.A.] | [Correct discrepancy or document equivalence] |

## 5. Track B — Publication workmanship (Mode 2 only)

### Narrative logic and structure
[Promises opened and closed; Abstract–Introduction–Results–Discussion–Conclusion consistency.]

### Main text and SI
[Missing/duplicate/contradictory material; figure/table/section SI cross-reference integrity.]

### Figures and tables
[Caption self-containment, panels, atom colors, coordinate axes, units, errors, sample size N, citation order.]

### References and journal compliance
[Reference order/duplicates/DOIs/style; target-journal limits and declarations where applicable.]

### Cover Letter Consistency Check
[When supplied: compare claims against Abstract/Conclusion, flag scope inflation and unfulfilled selling points, and verify numerical/methodological consistency. When absent: Not applicable.]

## 6. Severity-graded issues and dual-path corrections

| Severity | Location citation | Problem analysis | Path A — Add evidence | Path B — Narrow claim |
|---|---|---|---|---|
| Blocker / Major | [Section, paragraph [P###], Fig./Table/Eq., short quote] | [Scientific consequence and why current evidence is insufficient] | [Specific benchmark/control/convergence/sensitivity or alternative calculation + acceptance criterion] | [Replacement claim boundary: systems, conditions, assumptions, excluded regimes] |
| Minor | [Precise location + quote] | [Local scientific/technical improvement] | [Direct fix] | — |
| Editorial | [Precise location + quote or object ID] | [Presentation/format issue; Mode 2 only] | [Direct editorial fix] | — |

## 7. Minimal revision set that changes the decision

1. [Decision-critical scientific action]
2. [Second scientific action, if needed]
3. [Publication-workmanship action, clearly separated]
