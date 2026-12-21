# Mode 1 Rubric — Proposal Review (Ex-ante)

> **Scope lock:** This mode skips every format, word-count, layout, typography, language-polishing, and reference-style check. Do not report Editorial issues. Evaluate only scientific merit, falsifiability, computational feasibility, risk control, and expected contribution.

## Decision target

Decide whether the proposed research should proceed to compute, proceed only after scientific redesign, or stop before compute. Evaluate what the project could establish if executed successfully—not how attractive the prose or formatting is.

## Four pre-investment failure checks

### 1. Problem and hypothesis definition

**Questions**

- Is this a genuine unresolved question, or is it an already settled result, a terminology change, or a calculation without a decision-relevant question?
- Is the hypothesis explicit, causal where appropriate, non-circular, and falsifiable?
- Are the target observable and expected direction/magnitude stated? Are the system and condition boundaries clear?
- What specific possible result would make the hypothesis wrong?

**Red flags**

“Understand the mechanism”, “explore all possibilities”, or “prove universality” without a discriminating observable; a hypothesis defined by the output it is meant to explain; claims that accommodate every possible result.

### 2. Method-to-signal ratio and compute audit

**Questions**

- What is the effect size the project must resolve? What are the typical errors/biases of the chosen method for this observable?
- Is the expected method error materially smaller than the target effect? If not, can a benchmark establish a reliable correction/bound?
- Are high-accuracy benchmarks planned on representative configurations—not only the easiest structure?
- Are cutoff/basis, k-point, cell size, vacuum, trajectory, sampling, model capacity, fit, and numerical tolerances planned at a level tied to the claimed precision?
- Are there lower-cost calculations that can eliminate weak hypotheses before expensive runs?

**Required planning evidence**

A method/error budget; an independent reference set; benchmark systems and target observables; a convergence matrix with pass criteria; estimated compute demand and staged go/no-go points.

### 3. Variable decoupling and stop-loss design

**Questions**

- Are parameters fixed from independent sources, physical constraints, or training data that do not include the final target? Or will they be tuned until the desired answer appears?
- Are calibration and validation separated? Is there an independent validation set, holdout condition, blind benchmark, or forward prediction?
- Are competing hypotheses and counterexamples specified before observing the final outputs?
- Is the stop-loss criterion explicit: **what exact result, uncertainty, rank reversal, failed convergence, or sensitivity would directly falsify the proposal or end the project?**
- Can the team stop after an early cheap test rather than rationalize every outcome?

**Required planning evidence**

A parameter-provenance table; separation of calibration/validation; predeclared controls; and at least one quantitative kill criterion.

### 4. Expected contribution ceiling

Assume the planned calculations all succeed. Rate the best defensible outcome across the parallel contribution dimensions:

- `L1`: could the work make a concrete, non-trivial, falsifiable prediction for an untested material/condition/observable?
- `L2`: could it deliver a reusable descriptor, screening rule, protocol, or conceptual tool?
- `L3`: could it discriminate a contested mechanism, reorder causality, or correct a widely used explanation?
- `L4`: would it only reproduce a known result or confirm an established explanation?

State the highest plausible level and why. Then ask whether that ceiling justifies the compute, time, and opportunity cost. Do not inflate the ceiling based on speculative downstream impact.

## Mode 1 scoring and decision rules

For each check use `Pass`, `Conditional`, or `Fail`, with evidence from the proposal. A `Fail` in hypothesis falsifiability, method-to-signal fitness, or variable independence normally blocks compute until redesigned. A missing but readily designable benchmark/stop criterion is usually `Conditional`, not an automatic rejection.

Overall outcomes:

- **Proceed:** all four checks are Pass, or only bounded low-risk conditions remain; compute gates and stop rules are explicit.
- **Redesign before compute:** one or more scientific conditions must be fixed before meaningful compute begins.
- **Do not proceed as proposed:** the core question is not falsifiable, the method cannot resolve the target signal, or the planned reasoning is circular with no independent test.

## Mandatory Mode 1 report sections

1. Gate 1–3 status matrix and Gate 4 contribution rating.
2. Overall decision and the decisive scientific reason.
3. Hypothesis/observable/condition-window restatement.
4. Method-to-signal and compute feasibility audit.
5. Parameter-independence and anti-circularity audit.
6. **Stop-loss risk list:** exact result/threshold that kills or redirects the project.
7. **Must-fix before compute:** prioritized scientific prerequisites only.
8. Severity-graded issues. Every Blocker/Major includes a precise source location and both Path A (add evidence) and Path B (narrow claim).

**Forbidden in this mode:** comments about font, spacing, headings, page layout, document length, grammar, citation format, reference style, or journal templates.
