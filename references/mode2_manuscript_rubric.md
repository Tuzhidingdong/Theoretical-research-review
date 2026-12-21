# Mode 2 Rubric — Pre-submission Manuscript Review (Ex-post)

Mode 2 has two parallel tracks. Run the DOCX mechanical preflight first when a `.docx` manuscript is supplied; then verify and interpret its output during the review. Keep scientific validity separate from publishing workmanship.

## Mandatory first action for DOCX

```bash
python scripts/docx_preflight.py --mode manuscript --main <main.docx> [--si <si.docx>] [--cover-letter <cover-letter.docx>] [--out-dir <dir>]
```

The submission bundle is **Main + SI + optional Cover Letter**. When supplied, read `extracted_cover_letter.md` as well. Before citing JSON, verify Abstract word/paragraph counts and `abstract_boundary_warning`; confirm the extracted boundary excludes Keywords and body sections. Classify each alert TP / FP / not assessable and record any FP root cause. Verify all results against source text; never copy an alert uncritically. If preflight was not run, state why. Do not imply that the tool checked content it cannot see (for example, visual figure resolution or actual citation metadata).

# Track A — Scientific four-gate review

## Gate 1 — Claim scope and evidence alignment

- Split the Abstract and Conclusion into atomic claims. Include mechanistic, universal, comparative, predictive, stability, and performance claims.
- For each claim, record its true scope: model/system count, composition/structure, conditions, parameter range, observable, time/length scale, and assumptions.
- Identify the evidence supporting it: calculation, trajectory, dataset, figure/table, derivation, control, benchmark, or external reference.
- Mark whether the claim is **within scope**, **conditionally supported**, or **overbroad**. Pay special attention to universal claims supported by one or two idealized structures.
- Ensure the Abstract, Results, Discussion, and Conclusion make compatible claims.

## Gate 2 — Technical credibility and self-audit

- Check convergence against the quantity actually used to support the conclusion: basis/cutoff, k-points, cell/vacuum, geometry, sampling/trajectory, timestep, finite-size, replica statistics, uncertainty, and model tolerance as relevant.
- Audit reference states, units, charge/spin, solvation/environment, and baseline comparability.
- Ask whether method bias and omitted effects are small relative to the reported effect. Check sensitivity to assumptions and plausible alternative models.
- For ML models, inspect training coverage, OOD boundaries, energy and force errors, key-configuration ranking reversals, and independent reference validation.
- Check self-criticism: are limitations quantified and connected to the conclusions, or merely listed generically?

## Gate 3 — Closed reasoning, alternatives, and falsifiability

- Trace each headline claim from data through analysis and causal interpretation.
- Verify that a computed energy difference is not casually treated as a kinetic barrier, rate, or causal proof.
- Test whether simplified conditions (ideal surface, vacuum, implicit solvent, fixed charge, short trajectory, omitted transport/passivation, mean-field approximations) may change a mechanism or ranking.
- Require meaningful counterexamples and contrary literature to be addressed, not selectively omitted.
- Separate **explaining an already known trend** from **predicting an unknown outcome**. A known result rephrased as a prediction does not qualify as L1.
- Ensure the mechanism has a discriminating observable and a condition window an external group could test. Do not ask the theory author to perform that experiment.

## Gate 4 — Actual contribution level

Rate L1/L2/L3 independently (`Strong / Partial / Absent`) and L4 (`Yes / No`).

- **L1 prediction:** specific, non-trivial, potentially wrong prediction beyond the systems already used to construct/explain the result.
- **L2 transferable criterion/method/concept:** reusable and sufficiently specified for independent application.
- **L3 mechanism/field correction:** genuinely discriminates a mechanism, changes the causal interpretation, or corrects an established but weak explanation.
- **L4 reproduction:** confirmation only, without a substantiated L1/L2/L3 increment.

State the highest substantiated tier and the evidence. Do not reward ambition or speculative applications as demonstrated contribution.

# Track B — Academic publishing workmanship (Mode 2 only)

## B1. Narrative logic and structure

- Check whether Abstract → Introduction → Results → Discussion → Conclusion forms a closed argument.
- Identify introduction promises/questions that are never answered and conclusions that appear without an evidence path.
- Check whether the novelty statement is consistent with the actual contribution and prior work.
- Review section ordering, repetition, unexplained abbreviations, and figure/table callout flow. Expression edits are allowed here, not in Mode 1.

## B2. Main-text / Supporting Information integrity

- Check every main-text `Figure Sx` / `Fig. Sx` / `Table Sx` / `Section Sx` / `Note Sx` reference against the actual SI labels and content.
- Report missing labels (cited in text but absent in SI) and orphan SI objects (present but never cited).
- Check that method details are neither duplicated inconsistently nor omitted from both locations.
- Compare key numerical values, conditions, units, model labels, and figure/table statements across Abstract, main text, captions, tables, and SI.
- Treat the script's matching as label-based; verify semantic identity and content manually.

## B3. Figures and tables

- Captions should be self-contained enough to define panels, conditions, abbreviations, colors/atom identities, and plotted observables.
- Axes need variable names, units, readable scales, and consistent conventions. State whether error bars are SD, SEM, confidence intervals, or another quantity.
- Report sample size `N`, independent replicate count, and statistical method where applicable.
- Confirm atom colors/labels, coordinate axes, spin/charge labels, phase identities, and structural conventions are unambiguous.
- Check that every figure/table is cited in order and the caption describes what is actually shown. A DOCX text extraction cannot judge image resolution, legibility, or visual overlap; inspect rendered pages separately when available.

## B4. References and journal compliance

- Check first-citation order, duplicate entries/DOIs, incomplete entries, and consistency between in-text citations and bibliography.
- Check adaptation to the named target journal's reference style, section conventions, word limits, abstract limits, and required declarations when the journal is known.
- Do not claim DOI existence, retraction status, title/author accuracy, or metadata validation from this local script; use a reliable bibliographic source if that check is in scope.
- Keep all style and layout comments under `Editorial`, not under scientific severities.

## B5. Cover Letter consistency (mandatory when supplied)

- Compare every substantive novelty, universality, performance, mechanism, and application claim in the Cover Letter against the manuscript Abstract and Conclusion.
- Flag claims extending beyond the modeled systems, conditions, evidence, or uncertainty; also flag promised selling points not delivered in the Main or SI.
- Check numerical claims, study design, validation status, and the contribution tier across all three documents.
- Distinguish concise framing from scope inflation. The Cover Letter need not repeat the manuscript, but must not imply broader claims or evidence that the paper does not contain.
- If no Cover Letter is supplied, mark this check **Not applicable**.

## Mechanical preflight interpretation

Summarize the script output directly:

- Basic statistics: main/Abstract word counts, figure/table/equation labels, reference entries, actual DOCX tables.
- Figure/table first-citation order anomalies.
- Main-to-SI missing labels and SI orphan labels.
- Duplicate DOI and suspected duplicate reference entries.
- Abstract key-number occurrences outside Abstract and Conclusion as heuristic consistency prompts.

Each item must be marked `confirmed`, `not confirmed`, or `not assessable` after source verification, and classified **TP / FP** where applicable. For an FP, state the parser/document-structure root cause and corrected interpretation. Never convert a mechanical warning directly into a Blocker without assessing scientific impact.

## Positive calibration and reading strategy

Zero Blockers is a valid result when supported by evidence; do not inflate severity. Separate author-stated limitations/future directions from defects. A limitation becomes a required issue only when it directly weakens the central claim or invalidates the inference. For long SI files, scan the contents and figure/table inventory first, then deep-read Main-cited sections and methods, convergence/error-budget, sampling, and statistics/UQ sections. Use targeted cross-references to avoid omissions caused by unstructured, context-limited reading.

## Severity and decision

Use Blocker/Major/Minor for scientific issues. Use Editorial only for the publishing-workmanship track. Every Blocker/Major includes `[location citation] + [problem analysis] + [Path A add evidence] + [Path B narrow claim]`. An Editorial issue should carry a direct fix and must not demand new scientific evidence.

The final decision should clearly separate:

1. Scientific decision: reject as written / major scientific revision / minor scientific revision / scientifically sound.
2. Publication-workmanship state: ready / conditional / not ready, with precise editorial and SI/reference issues.

A manuscript can be scientifically sound but editorially unready, or polished but scientifically unsound. Never collapse these into one undifferentiated score.
