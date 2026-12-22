# Phase 1 MVP Acceptance Criteria

Run from repository root with Python 3. No third-party Python packages are permitted.

## 1. Fixture reproducibility

- [ ] `python tests/build_fixtures.py` succeeds and creates:
  - `tests/fixtures/sample_bad_proposal.docx`
  - `tests/fixtures/sample_bad_manuscript.docx`
  - `tests/fixtures/sample_bad_si.docx`
- [ ] Fixture binaries remain ignored by Git; only the builder is committed.
- [ ] Fixtures are minimal OOXML ZIP packages that can be recreated on a clean checkout.

## 2. DOCX extraction and script behavior

- [ ] CLI accepts exactly the documented mode values and `--main`; `--si` and `--out-dir` are optional.
- [ ] Paragraph text receives stable `[P001]`-style IDs; heading levels remain distinguishable.
- [ ] Tables are extracted as readable Markdown tables.
- [ ] `word/comments.xml` comments and `word/footnotes.xml` footnotes are extracted when present.
- [ ] Invalid paths, non-DOCX files, corrupt ZIPs, and missing document XML return a clear error and nonzero exit.
- [ ] Implementation imports only Python 3 standard-library modules.

## 3. Mode 1 isolation

Command:
```bash
python scripts/docx_preflight.py --mode proposal --main tests/fixtures/sample_bad_proposal.docx --out-dir .tmp/proposal
```

- [ ] Writes `extracted_main.md`, including text, headings, tables, comments, and footnotes.
- [ ] Reports basic word, paragraph, table, comment, and footnote counts.
- [ ] Explicitly reports `publication_format_checks: not_run_by_design`.
- [ ] Does not emit publication-format, typography, word-limit, layout, reference-style, or language-polishing warnings.
- [ ] The proposal fixture preserves its awkward formatting without a format-related alert.

## 4. Mode 2 mechanical checks

Command:
```bash
python scripts/docx_preflight.py --mode manuscript --main tests/fixtures/sample_bad_manuscript.docx --si tests/fixtures/sample_bad_si.docx --out-dir .tmp/manuscript
```

- [ ] Writes `extracted_main.md`, `extracted_si.md`, and `preflight_report.json`.
- [ ] Reports main/Abstract word counts (when Abstract is identified), figure/table/equation labels, references, and actual DOCX table count.
- [ ] Detects first citation order Figure 3 then Figure 2.
- [ ] Detects first citation order Table 2 then Table 1.
- [ ] Reports `Table S3` as cited in the main text but absent from the supplied SI.
- [ ] Reports SI orphan labels `Figure S4` and `Table S1`.
- [ ] Detects duplicate DOI `10.1234/example.5678`.
- [ ] Reports suspected exact duplicate reference entries when present.
- [ ] Extracts Abstract numeric values with units/multipliers and indicates which are not repeated in body/Conclusion for reviewer verification.
- [ ] Labels SI matching and numeric-consistency detection as heuristics; it must not claim to prove a scientific inconsistency.

No-SI boundary check:

```bash
python scripts/docx_preflight.py --mode manuscript --main tests/fixtures/sample_bad_manuscript.docx --out-dir .tmp/no-si
```

- [ ] With no SI file supplied, `si_supplied` is false and missing/orphan SI lists are empty; unknown coverage is not reported as missing.

## 5. Mode 1 review-output red lines

- [ ] Gate 1–3 each receive Pass / Conditional / Fail with evidence.
- [ ] Gate 4 separately rates L1/L2/L3 and L4; a strong contribution score cannot compensate for a failed validity gate.
- [ ] The report includes stop-loss risks with observable kill criteria and a must-fix-before-compute list.
- [ ] Every criticism is anchored to a source locator and short quote.
- [ ] Every Blocker/Major includes both Path A (specific benchmark/control/convergence/sensitivity calculation and criterion) and Path B (precise claim boundary without additional calculation).
- [ ] No formatting, word-count, layout, language-polishing, reference-style, or Editorial comments appear.

## 6. Mode 2 review-output red lines

- [ ] Gate 1–4 are reviewed in order; validity gates and contribution ceiling remain separate.
- [ ] Abstract and Conclusion claims are atomized and compared with actual systems, conditions, and evidence.
- [ ] Technical review addresses numerical convergence, sampling, model simplification, parameter independence, uncertainty, and (where applicable) MLIP force/OOD/ranking audits.
- [ ] Reasoning review includes alternatives/counterexamples and separates known-behavior explanations from genuinely novel predictions.
- [ ] The report includes a claim–evidence alignment table and a mechanical anomaly summary sourced from JSON.
- [ ] A separate publication-workmanship track checks narrative closure, main-text/SI integrity, figure/table self-containment (units, axes, atom colors, error bars and N), reference order/duplicate DOI, and journal formatting.
- [ ] Mechanical alerts are verified against source text before being elevated to scientific severity.
- [ ] Every Blocker/Major contains [location citation] + [problem analysis] + [Path A] + [Path B].

## 7. Global hard guardrails

- [ ] Never ask theoretical/computational authors to perform experiments themselves; request externally testable observables, condition windows, and falsification criteria instead.
- [ ] Lead every criticism with evidence; avoid generic reviewer language.
- [ ] Severity is exactly one of Blocker, Major, Minor, Editorial; Editorial is Mode 2 only.
- [ ] Mode 1 evaluates science/feasibility only.

## 8. Phase 2 — submission bundle, boundary safety, and false-positive calibration

- [ ] `python tests/build_fixtures.py` creates bad, good, and edge fixture sets, including all `sample_good_*` and `sample_edge_*` DOCX files.
- [ ] `--cover-letter <path.docx>` is accepted in manuscript mode and writes `extracted_cover_letter.md` with `[CL-P001]`, `[CL-P002]`, … IDs.
- [ ] The JSON report records `cover_letter_supplied`, `cover_letter_word_count`, and `cover_letter_paragraph_count`; absent Cover Letter is false/zero.
- [ ] Abstract starts at standalone `Abstract` or paragraph-start `Abstract:` and stops at Heading styles, Keywords/Key words/TOC/Graphical Abstract/Significance/Introduction/Main Text/Results, or numbered main sections.
- [ ] Abstract word/paragraph totals include only extracted Abstract content. More than 600 words or more than 3 paragraphs sets `abstract_boundary_warning` for manual verification.
- [ ] Cross-reference parser handles singular/plural Figures/Figs/Tables/Sections/Notes and Supplementary variants; expands ranges using hyphen/en dash/em dash/`to`; subfigure labels such as `2a–c` normalize to parent `2`.
- [ ] SI definitions recognize `Section S1`, paragraph-start `S1.` / `S1 `, and `Supplementary Figure/Table/Note/Section N` normalized to `Type SN`.
- [ ] `Zn(002)` does not count as an equation. Count only OMML paragraphs, explicit `Eq. (N)` / `Equation (N)` references, or tab/spacing-delimited trailing equation numbers.
- [ ] OMML `m:oMath` / `m:oMathPara` text is retained inline as `[MATH: ...]`.
- [ ] `<w:del>` / `<w:delText>` remain excluded; `<w:ins>` text remains included.
- [ ] References are counted only after a `References` / `Bibliography` heading; `1. Introduction` is never counted as a bibliography entry.
- [ ] Mode 1 stdout JSON explicitly contains `"issues": []`.
- [ ] Comment text is emitted once as `> [Comment #id] ...` below its anchored paragraph; no duplicate end-of-document Comments block is emitted.
- [ ] Edge fixture yields a 150-word Abstract, one OMML equation, one reference entry, no `Zn(002)` equation false positive, and expands Figures S1–S3 / Tables S1–S2.
- [ ] Bad fixtures retain the original four warning classes (Figure order, Table order, missing SI item, duplicate DOI); good fixtures have zero mechanical issues.
- [ ] `python -m unittest discover -s tests -p 'test_*.py' -v` passes using only the Python standard library.
- [ ] Reviewer audits Abstract extraction before citing JSON; classifies preflight alerts TP/FP and records FP root cause.
- [ ] Zero-Blocker review is explicitly valid; no severity inflation. Author-stated limitations are not required revisions unless they directly undermine the core claim.
- [ ] Long SI workflow starts with contents and figure/table inventory, then targeted deep reading of Main-cited and methods/error/statistics sections.
- [ ] Mode 2 package is Main + SI + optional Cover Letter; supplied Cover Letter receives a consistency audit against Abstract and Conclusion.

## 9. v2.0 — Two-Pass depth and anti-boilerplate acceptance red lines

### 9.1 Mandatory Two-Pass execution for both modes

- [ ] Mode 1 and Mode 2 cannot produce a final report directly from source material; both first complete a physically separated Pass 1 and save a review-specific artifact named exactly \`pass1_deep_audit.md\`.
- [ ] Repository \`references/pass1_deep_audit.md\` is the canonical template/protocol; it is not mistaken for the completed per-review artifact.
- [ ] Step 1 runs the unchanged \`scripts/docx_preflight.py\` whenever DOCX input is supplied. Mode 1 uses proposal extraction mode; Mode 2 uses manuscript mode and reads the Main + SI + optional Cover Letter bundle.
- [ ] Mode 2 preflight alerts are verified against extracted/source text and classified TP / FP / not assessable; each FP has a recorded parser/document-structure root cause. A preflight alert alone never creates a scientific Blocker/Major.
- [ ] If no DOCX is supplied, the report explicitly states that automated preflight was not run; no preflight result is fabricated.
- [ ] Pass 1 loads \`references/pass1_deep_audit.md\` and all applicable domain packs, completes all four forced interrogations, and is saved before any Pass 2 synthesis.
- [ ] Pass 1 contains no formatting, layout, reference-style, language-polishing, claim-overstatement, Title/Abstract/Conclusion/Cover Letter wording, or final severity/report comments.
- [ ] Pass 2 reads the saved Pass 1 artifact and preflight self-audit before loading the corresponding Mode 1/Mode 2 rubric and \`references/output_templates.md\`.
- [ ] \`scripts/docx_preflight.py\` remains unchanged; the existing eight unit-test regressions and real 8 MB manuscript acceptance remain in scope as a no-regression requirement.

### 9.2 Four forced Pass 1 artifacts

- [ ] **Table 1 — Physics & Math Ledger** contains the prescribed five columns: core model/scale; conservation and boundary closure; omitted physical/statistical terms; order-of-magnitude estimate of whether/how the omission flips the core conclusion; and internal contradiction scan (total sample vs subset, dominant energy term vs mechanism, model failure/rank reversal vs conclusion).
- [ ] Table 1 explicitly labels an omission \`Non-flipping\` whenever it cannot change the central ranking/causal/qualitative conclusion. Such a finding is ineligible for Major.
- [ ] A \`Not assessable\` item states what minimum analysis is needed and is not automatically treated as Major.
- [ ] **Table 2 — L1 Betting Ticket Test** distinguishes a genuinely prior prediction from post-hoc explanation; specifies an external observable, unit, system/condition window, and exact falsification condition; assigns \`Substantive\` or \`Hollow\`.
- [ ] If L1 is Hollow, **Minimum-Cost Bet** proposes 1–2 concrete untested systems or counterintuitive conditions, quantitative predicted outcomes, cheapest feasible calculations, and external kill criteria.
- [ ] **Table 3 — L2 Stranger-Takeaway Test** answers all three mandatory questions: (1) zero-retuning portability to a different system; (2) small-sample/overfit/circularity and independent holdout/negative controls; (3) quantitative failure/expiry boundary.
- [ ] **Table 4 — L3 Steelman Rival Test** constructs the strongest alternative that can explain the same data, states whether the original paper supplies genuinely discriminating evidence, and assigns \`Eliminates Rival\` or \`Plausible Story Only\`.
- [ ] A mechanism supported only by “consistency with observations” is \`Plausible Story Only\`, not full L3.
- [ ] Mode 1 fills Pass 1 ex-ante: unexecuted work is Planned / Unknown / Not assessable and L1/L2/L3 evaluate the **expected design ceiling**. Mode 2 fills Pass 1 ex-post from actual Main + SI evidence.

### 9.3 Pass 1 as the sole source of scientific Blocker/Major

- [ ] Every Blocker/Scientific Major cites a specific Pass 1 table and row plus the source-document locator.
- [ ] Every Major passes the **Magnitude-to-Flip Rule**: it states the affected observable/ranking, current separation/effect size, plausible error or omitted-term magnitude, and the explicit path by which the central conclusion flips.
- [ ] Generic missing k-point/cutoff convergence, three MD replicas, or more conditions is not a Major without a quantified flip path.
- [ ] A \`Non-flipping\` finding cannot be elevated to Major; an unquantified \`Not assessable\` finding cannot be elevated to Major.
- [ ] Zero Blockers/Majors is accepted when supported by evidence; there is no quota to fill.

### 9.4 Anti-boilerplate and correction-path locks

- [ ] All Title / Abstract / Main Text / Conclusion / Cover Letter scope/wording overreach is consolidated into at most one \`Claim-Scope Calibration\` issue with every location and one unified calibration rule.
- [ ] Wording-only overreach is never split into multiple Scientific Major items and never consumes a Major slot.
- [ ] Every Blocker/Major includes Path A (specific evidence/calculation and acceptance criterion) and Path B (exact narrowed claim boundary).
- [ ] Every Path B includes a distinct mandatory \`Ceiling Cost:\` line stating which L1/L2/L3 contribution is lost/retained and whether the paper/project falls to L4 without the core evidence.
- [ ] Mode 1 contains no Claim-Scope Calibration or publication-workmanship issue; Mode 2 uses a separate consolidated Claim-Scope Calibration section.

### 9.5 Report depth and ceiling-upgrade roadmap

- [ ] Template A and Template B summarize L1, L2, and L3 using the actual Pass 1 Betting Ticket, Stranger-Takeaway, and Steelman Rival results—not only \`Absent / Partial / Yes\` labels.
- [ ] Each report identifies the nearest L1/L2/L3 contribution track, supported by Pass 1 evidence.
- [ ] Each report includes a separate **Ceiling Upgrade Roadmap** with 1–2 highest-value decisive calculations/analyses, exact design/comparison, discriminating outcome/threshold, and explicit contribution-tier lift if successful.
- [ ] The Mode 1 roadmap raises the *expected design ceiling*; the Mode 2 roadmap raises the *substantiated manuscript contribution*.
- [ ] \`Core Scientific Issues (Blocker / Major)\` and \`Claim-Scope Calibration (Consolidated)\` are physically separate sections/tables. Only Pass 1 scientific findings enter the former.
- [ ] Cross-references to \`references/pass1_deep_audit.md\`, both mode rubrics, \`references/output_templates.md\`, domain packs, and the unchanged preflight script resolve to existing paths.
- [ ] \`README.md\` describes the Two-Pass architecture and the review-specific Pass 1 artifact.
- [ ] \`python -m unittest discover -s tests -v\` passes; the existing eight preflight unit tests remain green.


## 10. v3.0 pre-release — four-step code-evidence pipeline

### 10.1 Step 1 — DOCX extraction and mechanical preflight

- [ ] Mode 2 manuscript review runs the docx_preflight.py manuscript command before scientific review.
- [ ] Main + supplied SI + optional Cover Letter are processed into extracted_main.md, extracted_si.md when supplied, extracted_cover_letter.md when supplied, and preflight_report.json.
- [ ] Abstract boundaries are manually verified; every preflight alert is classified TP / FP / not assessable and each FP has a recorded root cause.
- [ ] The preflight script remains unchanged. Missing DOCX input is explicitly reported; no preflight artifact or result is fabricated.

### 10.2 Step 2 — mandatory external literature grounding

- [ ] The reviewer formulates 1–2 targeted --prior-art-query values from the manuscript's claimed L1 prediction / L2 criterion or descriptor.
- [ ] The reviewer formulates 2–3 system-specific --rival-query values for real competing mechanisms and counter-examples.
- [ ] lit_grounding.py is executed with repeatable query flags and produces literature_evidence.json and literature_evidence.md.
- [ ] The report records the exact query strings and evaluates returned title, abstract, DOI, year, venue, citation count, and API status; query hits are not treated as proof without reading their metadata.
- [ ] --offline is used only when the environment is explicitly known to have no external network access. The report then states that external literature verification was not executed.
- [ ] Failed / unresolved DOI lookups are distinguished from offline execution and from a valid no-result query.

### 10.3 Step 3 — table scan and quantitative checks

- [ ] quant_audit.py scan scans extracted_main.md and extracted_si.md when present and writes quant_tables.json / quant_tables.md.
- [ ] The reviewer inspects all tables, including small_n_warning, row/sample n, units, min_gap, DFT error-scale flags, and any missing extracted files.
- [ ] The reviewer creates checks.json from manuscript-derived parameters and runs quant_audit.py calc --checks-json checks.json; it writes quant_checks.json / quant_checks.md.
- [ ] At least 2–3 applicable checks are run against the paper's core assumptions, selected from boltzmann, md_barrier_ceiling, henderson_hasselbalch, transport_timescale, and dof_overfit_check.
- [ ] No pH, pKa, energy separation, diffusion coefficient, length, sampling time, concentration, current density, or independent sample count is invented. Missing inputs are marked Not assessable with their source gap.
- [ ] small_n_warning / min_gap are sourced from quant_tables.md; dof_overfit_check values are sourced from quant_checks.md and include dof, risk_level, and risk_reasons.

### 10.4 Step 4 — grounded adjudication and final report

- [ ] A completed review-specific pass1_deep_audit.md is saved after consuming the Step 1–3 artifacts and before any Pass 2 report is written.
- [ ] L1/L2 adjudication explicitly compares the claimed prediction / descriptor against prior-art query results, reports whether same-class precedents exist, and cites real DOI/year with the substantive difference.
- [ ] L1/L2 overfit and circularity analysis uses actual table n, small_n_warning, min_gap, and applicable dof_overfit_check outputs.
- [ ] L3 adjudication cites at least 1–2 real competing papers returned by rival queries, each with DOI/year, and states whether the manuscript contains evidence that discriminates against each mechanism.
- [ ] No competitor paper, DOI, year, abstract content, or quantitative output is fabricated. Unverified or missing evidence is explicitly Not assessable.
- [ ] Core Scientific Issues discussing energy error, sampling duration, protonation, transport omission, or small-sample risk quote exact quant_checks.md / quant_tables.md numbers and units (e.g. mole fraction, barrier ceiling eV, j_lim, min_gap, n, dof).
- [ ] Citation Audit records unresolved DOI metadata and title/abstract-to-manuscript-context mismatches with DOI, manuscript paragraph/location, lookup status, and disposition.
- [ ] output_templates.md includes the External Literature & Quantitative Evidence Summary anchor with exact executed queries, key DOI/year, citation-audit status, and exact quantitative results.
- [ ] Every Blocker / Scientific Major cites a Pass 1 table row and has a quantified path to a flipped core conclusion. Literature hits, tool warnings, and unquantified missing inputs cannot independently create a Major.
- [ ] Mode 2 report retains the separate Claim-Scope Calibration item and Path A / Path B / Ceiling Cost rules.

### 10.5 Required regression command

- [ ] python -m unittest discover -s tests -v passes all three suites: test_docx_preflight.py, test_lit_grounding.py, and test_quant_audit.py.
- [ ] No v3.0.0 tag is created during this pre-release. Real-manuscript acceptance is required before release tagging.
