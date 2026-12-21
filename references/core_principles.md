# Core Principles: Four-Gate Scientific Review

## Applicability and governing premise

This framework is intended for theoretical derivations, simulation/computational studies, statistical models, and quantitative mechanistic frameworks. Scientific claims must be **externally testable**; authors are not required to perform experiments themselves. A reviewer may request a quantitative observable, a material/system and condition window, a predicted magnitude or trend, and a falsification criterion that an independent group could evaluate.

Two questions must remain separate:

- **Can the work stand?** Gates 1–3 determine the minimum validity floor.
- **How good is the contribution?** Gate 4 sets the contribution ceiling.

A brilliant-sounding contribution cannot offset invalid premises, unreliable calculations, or a broken inference chain. Conversely, technically impeccable calculations do not by themselves establish high impact.

## Gate 1 — Claim localization

**Question:** What exactly does the work claim, and how broad is each claim?

1. Extract the central claims from the Abstract, stated objectives/hypotheses, Results, and Conclusion. Split compound statements into individually assessable claims.
2. For each claim, record its system, composition/structure, environmental or operating conditions, parameter range, observable, and causal scope.
3. Identify the actual evidence domain: number and diversity of systems, configurations, trajectories, samples, datasets, and tested conditions.
4. Compare claim width with evidence width. Flag universal/general language when only one idealized model, narrow parameter window, or limited sampling set has been examined.
5. Check that key terms (for example, “dominant”, “universal”, “rate-determining”, “stable”, “robust”, or “descriptor”) have operational definitions.

**Status rules**

- `Pass`: central claims are explicit, bounded, and consistent with the studied systems.
- `Conditional`: claims can be made defensible by specifying a missing condition boundary or operational definition.
- `Fail`: the central claim is unlocatable, unfalsifiable, internally contradictory, or materially broader than the evidence in a way that invalidates the paper's premise.

## Gate 2 — Technical credibility

**Question:** Would the method, numerical settings, sampling, and uncertainty allow the reported effect to be resolved?

Audit the full chain from assumptions and input parameters to numerical output. Ask:

- Are method-specific biases and omitted physics identified? Is their expected magnitude compared with the effect being interpreted?
- Are convergence checks appropriate to the observable (not merely a generic statement that the calculation converged)?
- Are benchmarks chosen independently of the result being optimized? Are reference data and baselines comparable in composition, charge, spin, geometry, solvation, and thermodynamic reference state?
- Are sampling duration, system size, ensemble, replicas, uncertainty, and rare-event limitations addressed where relevant?
- Are model training/validation splits independent, and is extrapolation/OOD risk assessed?
- Are uncertainties, sensitivity, and numerical stability reported at a scale relevant to the claimed effect?

**Status rules**

- `Pass`: numerical/methodological uncertainty is demonstrably controlled below the scale needed for the central interpretation.
- `Conditional`: one or more targeted benchmarks, convergence tests, or sensitivity checks are needed and can plausibly resolve the concern.
- `Fail`: the method is incompatible with the target signal, a critical input is ungrounded, or the result is numerically/sampling-wise indeterminate.

## Gate 3 — Closed reasoning chain

**Question:** Does each conclusion follow from the presented evidence, with alternatives and counterexamples treated fairly?

1. Trace each claim through observable → analysis → intermediate inference → mechanism → conclusion.
2. Distinguish correlation, energetic preference, kinetic control, causation, and mechanistic proof. Do not allow one to silently substitute for another.
3. Examine alternative explanations, confounders, control calculations, limiting cases, and known counterexamples.
4. Test whether model simplifications (ideal surfaces, vacuum, implicit solvent, fixed charge, short trajectories, mean-field assumptions, omitted transport/passivation, and so on) could reverse the ranking or causal interpretation.
5. Distinguish **retrospective explanation** of known observations from **prospective prediction** of an untested system, material, condition, or trend. Re-label a known trend as explanation unless the work genuinely predicts a new result.
6. Check conservation laws, dimensions, limiting behavior, and sign/magnitude consistency.
7. State the result that would falsify the mechanism or invalidate the interpretation.

**Status rules**

- `Pass`: inference is traceable, alternatives are reasonably bounded, and the stated limits match the evidence.
- `Conditional`: a specific control, counterexample analysis, or tighter inference wording is needed.
- `Fail`: a central mechanism is asserted without discriminating evidence, important contrary evidence is ignored, or the conclusion does not follow from the results.

## Gate 4 — Contribution level (parallel-ceiling model)

Gate 4 is not a weighted average. Assess each dimension separately. Breaking through **any one** of L1/L2/L3 can place a work in the excellent-contribution tier; breaking through several dimensions may represent top-tier work. A strong result in one dimension is not diluted by weakness in another, but it does not waive Gates 1–3.

### High-value parallel dimensions

- **L1 · Falsifiable prediction:** a concrete, non-trivial, potentially wrong prediction about a not-yet-tested material, system, condition window, quantitative observable, or counter-intuitive trend. The report must state what observation would disconfirm it.
- **L2 · Transferable criterion / method / concept:** a reusable descriptor, selection rule, computational protocol, quantitative criterion, or conceptual tool that other researchers can apply beyond the specific example. Transferability must be demonstrated or sharply bounded.
- **L3 · Mechanistic insight / field correction:** a causal re-ordering, a materially different way to pose the problem, a newly discriminated mechanism, or a correction/rejection of a prevalent but unsupported explanation.

### Baseline floor

- **L4 · Reproduction / confirmation:** reproduces an established result or applies a known explanation without a meaningful new prediction, transferable tool, or mechanistic correction. Reproducibility can be valuable, but it is not by itself a high-novelty contribution.

**Rating practice:** assign `Strong / Partial / Absent` to L1–L3 and `Yes / No` to L4. Then state the highest substantiated contribution tier. Do not call a claim L1 merely because it is phrased in future tense; the prediction must be specific, novel relative to established knowledge, and falsifiable.

## The eight standards of excellent research

1. **A real and consequential question:** addresses a knowledge gap or a decision that matters, not merely an available calculation.
2. **A sharp, falsifiable hypothesis:** identifies the key causal proposition and what result would prove it wrong.
3. **Method-to-signal fitness:** method error, sampling noise, and model bias are controlled below the target effect or explicitly bounded.
4. **Independent inputs and benchmarks:** parameters are determined independently; calibration is not disguised as validation.
5. **Robustness and sensitivity:** conclusions survive relevant convergence, alternative assumptions, parameter windows, and counterexamples.
6. **A closed causal argument:** evidence discriminates the proposed explanation from plausible alternatives.
7. **A meaningful increment:** delivers L1 prediction, L2 transferable value, or L3 mechanistic correction rather than only L4 confirmation.
8. **Transparent boundaries and reproducibility:** assumptions, limitations, data/protocol provenance, uncertainty, and failure conditions are visible.

## Severity and correction discipline

- `Blocker`: the central proposal/claim cannot stand without resolving the defect.
- `Major`: a major inference or a central conclusion is materially weakened.
- `Minor`: a localized improvement.
- `Editorial`: presentation/format issue, Mode 2 only.

Every Blocker/Major must specify both paths:

- **Path A — Add evidence:** exact benchmark/control/convergence/sensitivity/alternative calculation and a decision criterion.
- **Path B — Narrow the claim:** exact scope and condition boundary defensible without that new evidence.

For all issues, evidence comes first: precise document locator and short quote, then analysis and action.

## One-sentence governing principle

**A strong theoretical paper makes a bounded claim that its method can genuinely resolve, closes the inference against plausible alternatives, and contributes a falsifiable prediction, transferable tool, or mechanistic correction that others can independently test.**
