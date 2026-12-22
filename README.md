# Theoretical Research Review

A two-mode review Skill for theory-, computation-, and model-driven research. It separates scientific validity from the contribution ceiling and publication workmanship. Completed-manuscript reviews use a **four-step, code-evidence pipeline** with a two-pass scientific adjudication gate.

## Modes

- **Mode 1 — Proposal / Ex-ante:** assess the hypothesis, falsifiability, method-to-signal ratio, computational feasibility, independent parameterization, stop-loss criteria, and expected contribution ceiling. Do not produce manuscript-only formatting or publication-workmanship findings.
- **Mode 2 — Manuscript / Ex-post:** audit the actual Main + SI + optional Cover Letter package. The four-step evidence pipeline below is mandatory before the final report.

## Four-step evidence-driven pipeline (v3.0 pre-release)

### Step 1 — DOCX extraction and mechanical preflight

~~~bash
python scripts/docx_preflight.py --mode manuscript --main <main.docx> --si <si.docx> --cover-letter <cover-letter.docx> --out-dir .review/preflight
~~~

Omit --si / --cover-letter only when not supplied. Outputs: extracted_main.md, optional extracted_si.md and extracted_cover_letter.md, and preflight_report.json. Verify the Abstract boundary and classify alerts TP / FP / not assessable. The preflight script is a stable component and is not modified by this workflow.

### Step 2 — External literature grounding (mandatory)

Construct **1–2 --prior-art-query searches** for claimed L1 predictions / L2 criteria or descriptors, and **2–3 --rival-query searches** for actual competing mechanisms in the same system:

~~~bash
python scripts/lit_grounding.py --preflight-dir .review/preflight --prior-art-query "<L1/L2 prior-art query>" --rival-query "<system-specific rival mechanism 1>" --rival-query "<system-specific rival mechanism 2>" --out-dir .review/evidence
~~~

Outputs: literature_evidence.json and literature_evidence.md. Inspect DOI, title, abstract, year, venue, citation count, and API status. Use --offline only when the environment is explicitly confirmed to have no external network access; then state that literature verification was not executed.

### Step 3 — Table scan and quantitative / physical-scale audit (mandatory)

Scan all extracted Main/SI tables:

~~~bash
python scripts/quant_audit.py scan --preflight-dir .review/preflight --out-dir .review/evidence
~~~

Outputs: quant_tables.json and quant_tables.md. Review small_n_warning, numeric sample counts, units, min_gap, and error-scale flags.

Create checks.json from actual manuscript parameters and run at least **2–3 relevant checks**:

~~~bash
python scripts/quant_audit.py calc --checks-json .review/checks.json --out-dir .review/evidence
~~~

Outputs: quant_checks.json and quant_checks.md. Available checks: boltzmann, md_barrier_ceiling, henderson_hasselbalch, transport_timescale, and dof_overfit_check. Do not invent missing physical inputs; mark the affected check Not assessable.

### Step 4 — Evidence-grounded L1/L2/L3 adjudication and report

Complete and save the review-specific pass1_deep_audit.md using all Step 1–3 artifacts **before** writing the final report. Then use references/output_templates.md for Pass 2.

- **L1 / L2:** compare claims against prior-art results, state whether same-class precedents exist, and cite real DOI/year. Address overfit using quant_tables.md (small_n_warning, min_gap) and quant_checks.md (dof_overfit_check).
- **L3:** cite 1–2 actual rival papers found by the rival queries, with DOI/year; test whether the manuscript's evidence excludes those mechanisms. No LLM-invented counter-literature.
- **Core Scientific Issues:** quote exact computed values for energy separations, sampling barrier ceilings, protonation fractions, transport limits (j_lim), sample size and degrees of freedom.
- **Citation Audit:** report unresolved DOIs and any title/abstract metadata that conflicts with its manuscript citation context, with paragraph locator and disposition.

Inside Step 4, Pass 1 completes the Physics & Math Ledger and L1/L2/L3 tests and is saved to disk; Pass 2 synthesizes the report. Every Blocker / Scientific Major must cite a Pass 1 row and demonstrate a quantified path to flipping the core conclusion. A script warning or search result alone is not a Major.

## Review guardrails

- Never require theory/computation authors to perform experiments; specify externally testable observables, conditions, and falsification criteria instead.
- Anchor findings to source paragraph / figure / table / equation and short quotations.
- Non-flipping issues remain Minor at most. An unquantified or missing input is Not assessable, not an automatic Major.
- Every Blocker/Major includes Path A (specific evidence needed), Path B (exact narrowed claim), and a Ceiling Cost.
- Consolidate Mode 2 wording/scope overreach into one Claim-Scope Calibration item. A sound review may contain zero Blockers and zero Majors.

## Tests

Run the full suite from the repository root:

~~~bash
python -m unittest discover -s tests -v
~~~

The suite covers the DOCX preflight, literature grounding, and quantitative audit engines. See tests/acceptance_criteria.md for the execution and report acceptance contract.

## v3.0 status

Pre-release only. No v3.0.0 tag is created until real-manuscript acceptance validates the full evidence chain.
