# Mode 2 Rubric — Pre-submission Manuscript Review (Ex-post)

> **Two-Pass lock:** Mode 2 must complete the mechanical preflight (Step 1), then save the filled \`pass1_deep_audit.md\` (Pass 1), and only then apply this rubric and write the final report (Pass 2). A one-pass manuscript review is prohibited.

Mode 2 has two separate Pass 2 tracks: scientific validity and publication workmanship. The reviewed submission bundle is **Main + SI + optional Cover Letter**. Keep scientific defects separate from wording/scope calibration and publishing workmanship.

## 1. Mandatory workflow and source-of-truth rules

### Step 1 — DOCX mechanical preflight

When DOCX files are supplied, run:

\`\`\`bash
python scripts/docx_preflight.py --mode manuscript --main <main.docx> [--si <si.docx>] [--cover-letter <cover-letter.docx>] [--out-dir <dir>]
\`\`\`

Read \`extracted_main.md\`, \`extracted_si.md\` when present, \`extracted_cover_letter.md\` when supplied, and \`preflight_report.json\`. Before citing JSON, verify Abstract word/paragraph counts and \`abstract_boundary_warning\`; confirm the extracted boundary excludes Keywords and body sections. Classify each alert TP / FP / not assessable and record any FP root cause. Verify all results against source text; never copy an alert uncritically. If no DOCX is supplied, explicitly state preflight was not run. Do not imply the tool checked content it cannot see (e.g. visual figure resolution or actual citation metadata).

### Step 2 — Pass 1 scientific dissection

Load \`references/pass1_deep_audit.md\` and all applicable domain packs. Complete and save the review-specific \`pass1_deep_audit.md\` artifact before drafting any final report. Pass 1 must include:

1. **Physics & Math Ledger:** conservation/boundary closure, omitted terms, scale estimates, magnitude-to-flip reasoning, and internal contradictions.
2. **L1 Betting Ticket Test:** true prior predictions versus post-hoc explanation, external observable/condition window, exact falsifier, and Minimum-Cost Bet if Hollow.
3. **L2 Stranger-Takeaway Test:** zero-retuning portability, independent validation/negative controls and overfit/circularity audit, quantitative expiry boundary.
4. **L3 Steelman Rival Test:** the strongest alternative that can explain the data and whether actual discriminating evidence eliminates it.

Pass 1 cannot discuss formatting, references, language polishing, claim overstatement, or Title/Abstract/Conclusion/Cover Letter wording. It is restricted to scientific substance. Refer to the completed table/row IDs when raising scientific issues in Pass 2.

### Step 3 — Pass 2 scientific and workmanship synthesis

Read the saved Pass 1 artifact and Step 1 preflight/self-audit. Then apply this rubric and \`references/output_templates.md\`.

**Severity provenance lock:** every Blocker and Scientific Major must be traceable to a specific Pass 1 table/row and a source-document locator. The Pass 1 dissection is the only legal source of these severities. A preflight warning or a wording problem cannot create a Blocker/Scientific Major on its own. A row marked \`Non-flipping\` cannot be promoted to Major. If the magnitude needed to flip a central result is unknown, classify the concern as Not assessable and do not call it Major until the flip path is quantified.

## 2. Track A — Scientific four-gate review

### Gate 1 — Claim substance and evidence alignment

- Split the central scientific claims into atomic propositions. For scientific testing, describe the substance being asserted, not whether the prose is too forceful.
- For each proposition, record its true scientific scope: model/system count, composition/structure, conditions, parameter range, observable, time/length scale, assumptions, and causal reach.
- Identify supporting evidence: calculation, trajectory, dataset, figure/table, derivation, control, benchmark, or external reference.
- Mark whether the scientific proposition is within scope, conditionally supported, or unsupported. Pay special attention to universal conclusions supported by one or two idealized structures.
- Verify that Abstract, Results, Discussion, and Conclusion do not make contradictory scientific statements. The wording/scope-calibration issue itself is consolidated separately under Pass 2, Track B.
- Ensure key terms such as “dominant”, “universal”, “rate-determining”, “stable”, “robust”, and “descriptor” have operational scientific definitions.

### Gate 2 — Technical credibility and self-audit

- Check convergence against the quantity actually used to support the conclusion: basis/cutoff, k-points, cell/vacuum, geometry, sampling/trajectory, timestep, finite-size, replica statistics, uncertainty, and model tolerance as relevant.
- Audit reference states, units, charge/spin, solvation/environment, and baseline comparability.
- Ask whether method bias and omitted effects are large enough to change the result. Quantify their plausible scale against the reported effect and state whether they could reverse the ranking or qualitative inference.
- For ML models, inspect training coverage, OOD boundaries, energy and force errors, key-configuration ranking reversals, and independent reference validation.
- Check whether the study's own numerical subsets, dominant energy terms, failure regions, or ranking reversals contradict the stated mechanism or central result.
- Check self-criticism: are limitations quantified and connected to the conclusions, or merely listed generically?

**Magnitude-to-Flip Rule**

A generic request for “more k-point/cutoff convergence”, “three independent MD trajectories”, “more operating conditions”, or similar robustness work is not a Major by itself. Before any such issue can become Major, state:

1. the affected observable, ordering, or causal conclusion;
2. the current effect size/separation and its uncertainty;
3. the plausible magnitude/range of the omitted term, numerical error, or sampling bias; and
4. the explicit mechanism by which it crosses the decision threshold and flips the core conclusion.

If the issue cannot flip the conclusion, it is \`Non-flipping\` and Minor at most. If its scale is unknown, mark Not assessable and propose the minimum diagnostic; do not infer Major status.

### Gate 3 — Closed reasoning, alternatives, and falsifiability

- Trace each headline claim from data through analysis and causal interpretation.
- Verify that a computed energy difference is not casually treated as a kinetic barrier, rate, or causal proof.
- Test whether simplified conditions (ideal surface, vacuum, implicit solvent, fixed charge, short trajectory, omitted transport/passivation, mean-field approximations) may change a mechanism or ranking; quantify the scale rather than merely listing omissions.
- Construct a steelman alternative capable of explaining the same observations. Test whether the author's evidence distinguishes the preferred mechanism from that rival.
- Separate **explaining an already known trend** from **predicting an unknown outcome**. A known result rephrased as a prediction does not qualify as L1.
- Ensure a proposed mechanism has a discriminating observable and a condition window an external group could test. Do not ask the theory author to perform that experiment.

### Gate 4 — Actual contribution level: three parallel ceilings

Rate L1/L2/L3 independently from the completed Pass 1 artifact and L4 as the confirmation baseline.

- **L1 — Substantive falsifiable prediction:** at least one non-trivial prediction beyond the systems used to construct/explain the result, fixed before the result is known, with external observable, condition window, and exact disconfirmation condition. Otherwise L1 is Hollow.
- **L2 — Stranger-transferable criterion/method/concept:** an independent group can apply a sufficiently specified rule/protocol to a new system without refitting to its own outcome; holdouts/negative examples and a quantitative failure boundary support transfer. A rule that works only on its calibration sample is not full L2.
- **L3 — Rival-eliminating mechanistic insight/field correction:** discriminating evidence eliminates the strongest plausible rival and changes a causal interpretation or corrects an established explanation. Mere consistency with the preferred story is \`Plausible Story Only\`, not full L3.
- **L4 — Reproduction/confirmation:** confirmation of a known result or explanation without a substantiated L1/L2/L3 increment.

State the highest substantiated tier and its evidence. Do not reward ambition or speculative applications as demonstrated contribution.

## 3. Track B — Academic publishing workmanship (Mode 2 only)

Track B may evaluate presentation, document integrity, and scope phrasing after Pass 1. It cannot retroactively change Pass 1 findings or create a Scientific Major.

### B1. Narrative logic and structure

- Check whether Abstract → Introduction → Results → Discussion → Conclusion forms a closed argument.
- Identify introduction promises/questions that are never answered and conclusions that appear without an evidence path.
- Check whether novelty framing is consistent with the demonstrated contribution and prior work; place wording/scope discrepancies in the single consolidated Claim-Scope Calibration item.
- Review section ordering, repetition, unexplained abbreviations, and figure/table callout flow. Expression edits are allowed here, not in Mode 1.

### B2. Main-text / Supporting Information integrity

- Check every main-text \`Figure Sx\` / \`Fig. Sx\` / \`Table Sx\` / \`Section Sx\` / \`Note Sx\` reference against the actual SI labels and content.
- Report missing labels (cited in text but absent in SI) and orphan SI objects (present but never cited).
- Check that method details are neither duplicated inconsistently nor omitted from both locations.
- Compare key numerical values, conditions, units, model labels, and figure/table statements across Abstract, main text, captions, tables, and SI.
- Treat the script's matching as label-based; verify semantic identity and content manually.

### B3. Figures and tables

- Captions should be self-contained enough to define panels, conditions, abbreviations, colors/atom identities, and plotted observables.
- Axes need variable names, units, readable scales, and consistent conventions. State whether error bars are SD, SEM, confidence intervals, or another quantity.
- Report sample size \`N\`, independent replicate count, and statistical method where applicable.
- Confirm atom colors/labels, coordinate axes, spin/charge labels, phase identities, and structural conventions are unambiguous.
- Check that every figure/table is cited in order and the caption describes what is actually shown. A DOCX text extraction cannot judge image resolution, legibility, or visual overlap; inspect rendered pages separately when available.

### B4. References and journal compliance

- Check first-citation order, duplicate entries/DOIs, incomplete entries, and consistency between in-text citations and bibliography.
- Check adaptation to the named target journal's reference style, section conventions, word limits, abstract limits, and required declarations when the journal is known.
- Do not claim DOI existence, retraction status, title/author accuracy, or metadata validation from the local script; use a reliable bibliographic source if that check is in scope.
- Keep style and layout comments under \`Editorial\`, never under scientific severities.

### B5. Cover Letter consistency (mandatory when supplied)

- Compare every substantive novelty, universality, performance, mechanism, and application statement in the Cover Letter against the manuscript's actual scientific evidence.
- Record all Cover Letter scope inflation together with related Title, Abstract, Main Text, and Conclusion locations in the **single consolidated Claim-Scope Calibration** item.
- Flag unfulfilled selling points and numerical/methodological inconsistencies. A concise Cover Letter need not repeat the manuscript but must not imply broader evidence than the paper contains.
- If no Cover Letter is supplied, mark this check **Not applicable**.

### B6. Claim-Scope Calibration (Consolidated) — one item maximum

- Consolidate all wording/scope overreach spanning **Title / Abstract / Main Text / Conclusion / Cover Letter** into no more than **one** issue.
- In that one item, list every relevant source location and short quote; state the actual computed systems/conditions; provide one consistent calibration rule and replacement scope for all locations.
- Do not split one broad-claim problem into multiple Scientific Major items. This item is not a Scientific Major and does not consume a Major slot.
- If an underlying scientific inference is independently invalid, it must be demonstrated by a Pass 1 finding and reported separately as a genuine scientific issue; the wording concern remains consolidated in this one item.
- Do not create this item in Mode 1.

## 4. Mechanical preflight interpretation

Summarize the script output directly:

- Basic statistics: main/Abstract word counts, figure/table/equation labels, reference entries, actual DOCX tables.
- Figure/table first-citation order anomalies.
- Main-to-SI missing labels and SI orphan labels.
- Duplicate DOI and suspected duplicate reference entries.
- Abstract key-number occurrences outside Abstract and Conclusion as heuristic consistency prompts.

Each item must be marked \`confirmed\`, \`not confirmed\`, or \`not assessable\` after source verification, and classified **TP / FP / N.A.** where applicable. For an FP, state the parser/document-structure root cause and corrected interpretation. Never convert a mechanical warning directly into a Blocker or Major without an independent Pass 1 scientific finding.

## 5. Positive calibration and reading strategy

Zero Blockers is a valid result when supported by evidence; do not inflate severity. Separate author-stated limitations/future directions from defects. A limitation becomes a required issue only when it directly weakens the central claim or invalidates the inference. For long SI files, scan the contents and figure/table inventory first, then deep-read Main-cited sections and methods, convergence/error-budget, sampling, and statistics/UQ sections. Use targeted cross-references to avoid omissions caused by unstructured, context-limited reading.

## 6. Severity, correction paths, and decision

Use Blocker/Major/Minor for scientific issues. Use Editorial only for the publishing-workmanship track. Every Blocker/Major must contain:

- source-document locator and short quotation;
- Pass 1 table/row reference;
- analysis of the scientific consequence;
- Path A — exact additional calculation/benchmark/control and its acceptance or flip threshold;
- Path B — exact narrowed claim boundary without the core new evidence; and
- a separate **Ceiling Cost:** line stating the contribution tier retained/lost (including whether the manuscript falls to L4).

A Pass 1 \`Non-flipping\` finding cannot be Major. Wording/scope issues must be consolidated as one Claim-Scope Calibration item and cannot be counted as Scientific Major.

The final decision must clearly separate:

1. Scientific decision: reject as written / major scientific revision / minor scientific revision / scientifically sound.
2. Publication-workmanship state: ready / conditional / not ready, with precise editorial and SI/reference issues.

A manuscript can be scientifically sound but editorially unready, or polished but scientifically unsound. Never collapse these into one undifferentiated score.

## 7. Ceiling Upgrade Roadmap

The final report must identify which of L1/L2/L3 the manuscript is closest to, based on actual Pass 1 results, and propose **1–2 highest-value decisive calculations/analyses**. For each, state the required comparison, expected discriminating outcome, cost/feasibility rationale, and exactly how a successful result would raise the contribution tier. Do not list generic extra calculations with no ceiling effect.
