# Mode 1 Rubric — Proposal Review (Ex-ante)

> **Scope lock:** Mode 1 evaluates scientific merit, falsifiability, computational feasibility, risk control, and the *expected* contribution ceiling only. Skip every format, word-count, layout, typography, language-polishing, reference-style, and journal-compliance check. Do not report Editorial or Claim-Scope Calibration issues.

> **Two-Pass lock:** Complete and save the filled \`pass1_deep_audit.md\` using \`references/pass1_deep_audit.md\` before applying this rubric. This rubric is a Pass 2 synthesis instrument; it cannot replace the four Pass 1 tables.

## Decision target

Decide whether the proposed research should proceed to compute, proceed only after scientific redesign, or stop before compute. Evaluate what the project could establish if executed successfully—not how attractive the prose or formatting is.

## Mandatory two-pass use

### Pass 1 — expected-ceiling audit

For a proposal, Pass 1 is **ex-ante**. Assess the planned design, not hypothetical results as though they already existed. Every unrun calculation is Planned / Unknown / Not assessable. Complete all four tables in \`references/pass1_deep_audit.md\`:

1. Physics & Math Ledger: planned equations, boundary/conservation closure, omitted terms, and the magnitude at which an omitted term could reverse the expected outcome.
2. L1 Betting Ticket Test: whether the proposal predefines an unknown-system prediction, measurable quantity, operating window, and kill criterion. If Hollow, give 1–2 Minimum-Cost Bets.
3. L2 Stranger-Takeaway Test: whether a rule/protocol is designed to transfer without external refitting, and whether holdouts, negative controls, and failure boundaries are planned.
4. L3 Steelman Rival Test: whether the project predefines a decisive calculation/observable that can eliminate the strongest alternative explanation.

These L1/L2/L3 tests estimate the **expected contribution ceiling**: does the project design a falsifiable bet, a transferable criterion, or evidence capable of killing a rival hypothesis? Do not award a ceiling merely because the proposal mentions prediction, universality, or mechanism.

### Pass 2 — proposal decision

Read the completed Pass 1 artifact and the Step 1 preflight result (if a DOCX was supplied), then apply this rubric and \`references/output_templates.md\`. Every Blocker/Major must cite a Pass 1 table/row. A feasibility concern that has not been shown to flip a scientific decision cannot be upgraded to Major. Mode 1 must never produce formatting or language-polishing feedback.

## Four pre-investment failure checks

### 1. Problem and hypothesis definition

**Questions**

- Is this a genuine unresolved question, or an already settled result, terminology change, or calculation without a decision-relevant question?
- Is the hypothesis explicit, causal where appropriate, non-circular, and falsifiable?
- Are the target observable and expected direction/magnitude stated? Are the system and condition boundaries clear?
- What specific possible result would make the hypothesis wrong?

**Red flags**

“Understand the mechanism”, “explore all possibilities”, or “prove universality” without a discriminating observable; a hypothesis defined by the output it is meant to explain; claims that accommodate every possible result.

### 2. Method-to-signal ratio and compute audit

**Questions**

- What is the effect size the project must resolve? What are the typical errors/biases of the chosen method for this observable?
- Is expected method error materially smaller than the target effect? If not, can an independent benchmark establish a reliable correction/bound?
- Are high-accuracy benchmarks planned on representative configurations—not only the easiest structure?
- Are cutoff/basis, k-point, cell size, vacuum, trajectory, sampling, model capacity, fit, and numerical tolerances tied to the precision and ranking the project intends to claim?
- Are there lower-cost calculations that can eliminate weak hypotheses before expensive runs?

**Magnitude-to-Flip requirement**

For every proposed convergence, sampling, replica, or additional-condition task, specify the relevant observable, expected effect size/separation, plausible error scale, and the path to a changed ranking or qualitative conclusion. If the omission cannot flip the conclusion, label it \`Non-flipping\` and treat it as Minor at most. If the magnitude is unknown, mark Not assessable and design the minimum diagnostic; do not call it Major by default.

**Required planning evidence**

A method/error budget; independent reference set; benchmark systems and target observables; a convergence matrix with observable-specific pass/flip criteria; estimated compute demand; and staged go/no-go points.

### 3. Variable decoupling and stop-loss design

**Questions**

- Are parameters fixed from independent sources, physical constraints, or training data that do not include the final target? Or will they be tuned until the desired answer appears?
- Are calibration and validation separated? Is there an independent validation set, holdout condition, blind benchmark, or forward prediction?
- Are competing hypotheses and counterexamples specified before observing final outputs?
- Is the stop-loss criterion explicit: **what exact result, uncertainty, rank reversal, failed benchmark, or sensitivity would directly falsify the proposal or end the project?**
- Can the team stop after an early cheap test rather than rationalize every outcome?

**Required planning evidence**

A parameter-provenance table; separation of calibration/validation; predeclared controls; at least one quantitative kill criterion; and one negative control expected to fail where applicable.

### 4. Expected contribution ceiling — independent L1/L2/L3 tests

Assume the planned calculations all succeed. Rate the **three parallel dimensions independently** using the Pass 1 table evidence:

- **L1 — Substantive betting prediction:** Is there at least one non-trivial prediction for an untested system/condition/observable, fixed before the result is known, with a measurable condition window and a precise external falsification criterion? If the project only explains known trends, L1 is Hollow.
- **L2 — Stranger-transferable criterion/method:** Can a group with a different system use the descriptor/protocol without re-fitting to its own outcomes? Is a holdout/negative case planned, and is the quantitative expiry boundary known? A rule calibrated and evaluated on the same tiny sample is not a full L2 contribution.
- **L3 — Rival-eliminating mechanism insight:** Does the plan contain a discriminating calculation or observable that would make the strongest alternative mechanism fail? Mere consistency with the preferred story is not full L3.
- **L4 — Reproduction/confirmation:** Would successful execution only confirm a known result or explanation without a substantiated L1/L2/L3 increment?

State each dimension's expected status and the highest plausible tier. Explain whether the compute/time/opportunity cost is justified. Do not inflate the ceiling based on speculative downstream impact.

## Mode 1 scoring and decision rules

For each validity gate use \`Pass\`, \`Conditional\`, or \`Fail\`, with evidence from the proposal and Pass 1. A \`Fail\` in hypothesis falsifiability, method-to-signal fitness, or variable independence normally blocks compute until redesigned. A missing but readily designable benchmark/stop criterion is usually \`Conditional\`, not an automatic rejection.

- **Proceed:** all four checks are Pass, or only bounded low-risk conditions remain; compute gates and stop rules are explicit.
- **Redesign before compute:** one or more scientific conditions must be fixed before meaningful compute begins.
- **Do not proceed as proposed:** the core question is not falsifiable, the method cannot resolve the target signal, or the planned reasoning is circular with no independent test.

### Severity-source lock

Blocker/Major issues may only be raised from specific Pass 1 findings. Every Major must demonstrate a quantitative flip path. A \`Non-flipping\` omission or a generic convergence preference is Minor at most. For every Blocker/Major, provide Path A and Path B; Path B must include a distinct \`Ceiling Cost:\` statement naming the contribution tier lost/retained if the project narrows its claim without adding core evidence.

## Mandatory Mode 1 report sections

1. Gate 1–3 status matrix and an L1/L2/L3 contribution-ceiling summary based on the actual Pass 1 tests.
2. Overall decision and decisive scientific reason.
3. Hypothesis / observable / condition-window restatement and exact falsification boundary.
4. Method-to-signal, error-budget, and compute-feasibility audit.
5. Parameter-independence, holdout, negative-control, and anti-circularity audit.
6. **Stop-loss risk list:** exact result/threshold that kills or redirects the project.
7. **Must-fix before compute:** prioritized scientific prerequisites only.
8. **Ceiling Upgrade Roadmap:** identify the nearest L1/L2/L3 track and 1–2 highest-value calculations/analyses that can raise the expected ceiling.
9. Severity-graded scientific issues. Every Blocker/Major includes a precise source location, a Pass 1 table/row reference, Path A, Path B, and Ceiling Cost.

**Forbidden in this mode:** comments about font, spacing, headings, page layout, document length, grammar, citation format, reference style, journal templates, Title/Abstract/Conclusion wording, or other publication-workmanship issues.
