# Theoretical Research Review

A two-mode, **Two-Pass adversarial review** Skill for theory-, computation-, and model-driven research. It separates whether a project can stand up scientifically from how strong and publication-ready a completed manuscript is. Both modes must complete a red-team science audit before a final report can be written.

## Modes

- **Mode 1 — Proposal / Ex-ante:** assess the research question, falsifiable hypothesis, method-to-signal ratio, computational feasibility, independent parameterization, stopping rules, and *expected* contribution ceiling. Ignore formatting, word limits, layout, language polishing, and reference style.
- **Mode 2 — Manuscript / Ex-post:** review the actual Main + SI + optional Cover Letter evidence through scientific and publication-workmanship tracks. For DOCX, the unchanged mechanical preflight runs before the scientific audit.

## Two-Pass architecture (v2.0)

A one-step final report is prohibited in both modes.

1. **Step 1 — Mechanical preflight:** run \`scripts/docx_preflight.py\` for supplied DOCX input. Mode 1 uses proposal extraction only; Mode 2 uses manuscript mode and self-audits Abstract boundaries and all alerts as TP / FP / not assessable. If no DOCX is supplied, record that preflight was not run.
2. **Pass 1 — Red-team physics/math and contribution-ceiling dissection:** load \`references/pass1_deep_audit.md\` plus every applicable domain pack. Complete the four forced tables—Physics & Math Ledger, L1 Betting Ticket Test, L2 Stranger-Takeaway Test, and L3 Steelman Rival Test—and save a filled, review-specific artifact named exactly \`pass1_deep_audit.md\` in the review work directory. Mode 1 evaluates the planned/expected ceiling; Mode 2 audits actual Main + SI evidence. Pass 1 must not discuss formatting, references, language polishing, or wording overreach.
3. **Pass 2 — Chief-editor synthesis:** read the saved Pass 1 artifact and preflight self-audit, then load the matching mode rubric and \`references/output_templates.md\`. All scientific Blocker/Major findings must cite a Pass 1 row; a \`Non-flipping\` issue cannot be Major. The final report separates Core Scientific Issues from the single consolidated Claim-Scope Calibration item (Mode 2 only), includes Path B **Ceiling Cost** for every Blocker/Major, and supplies a 1–2 item Ceiling Upgrade Roadmap.

The repository file \`references/pass1_deep_audit.md\` is the canonical protocol/template. Each review must create its own filled artifact; do not treat the blank template as a completed audit.

## Quick start

The Skill entry point is [SKILL.md](SKILL.md). Read the general decision framework in \`references/core_principles.md\`, then complete the Pass 1 template and matching mode rubric. For atomistic/computational chemistry, load \`references/domain_packs/atomistic_comp_chem.md\`; for Bayesian, meta-analysis, censoring, sensitivity, or UQ methods, also load \`references/domain_packs/stats_meta_uq.md\`. Load every relevant pack for mixed-method papers.

### DOCX preflight (Python 3 standard library only)

\`\`\`bash
# Generate reproducible minimal fixtures
python tests/build_fixtures.py

# Proposal: extraction + basic word count only; no publishing/format warnings
python scripts/docx_preflight.py \\
  --mode proposal \\
  --main tests/fixtures/sample_bad_proposal.docx \\
  --out-dir .preflight/proposal

# Manuscript: extraction + deterministic mechanical checks
python scripts/docx_preflight.py \\
  --mode manuscript \\
  --main tests/fixtures/sample_bad_manuscript.docx \\
  --si tests/fixtures/sample_bad_si.docx \\
  --cover-letter tests/fixtures/sample_good_cover_letter.docx \\
  --out-dir .preflight/manuscript
\`\`\`

The command writes \`extracted_main.md\`; when SI is supplied it also writes \`extracted_si.md\`, and when a Cover Letter is supplied it writes \`extracted_cover_letter.md\` with \`[CL-P###]\` identifiers. Manuscript mode additionally writes \`preflight_report.json\`, including Cover Letter counts and an Abstract-boundary warning when manual verification is needed. Without \`--out-dir\`, output goes to \`<main-file-stem>_preflight/\` beside the main DOCX.

**Stability boundary:** \`scripts/docx_preflight.py\` is unchanged by the v2.0 review-workflow refactor. The Two-Pass logic lives in the Skill, reference protocols, rubrics, and report templates.

## Review invariants

1. Never ask theory/computation authors to perform experiments themselves. Request externally testable quantitative observables, condition windows, and falsification criteria instead.
2. Anchor every criticism to the source: paragraph ID, section, figure/table/equation, and a short quotation where possible.
3. Classify each scientific issue as \`Blocker\`, \`Major\`, or \`Minor\`; \`Editorial\` is Mode 2 only.
4. Every Blocker/Major must include both **Path A — add evidence** and **Path B — narrow the claim**; Path B must also state the **Ceiling Cost**.
5. A Major requires a quantified plausible path from error/omission to a flipped core result. \`Non-flipping\` robustness suggestions remain Minor at most.
6. Consolidate all manuscript Title/Abstract/Main/Conclusion/Cover Letter wording-scope overreach into at most one \`Claim-Scope Calibration\` item; never split it into multiple Scientific Major issues.
7. Gate 1–3 establish validity; Gate 4 rates L1/L2/L3/L4 contribution. A high novelty score cannot compensate for a failed validity gate.
8. A sound review may contain zero Blockers and zero Majors.

## Outputs

Use the structured report formats in \`references/output_templates.md\`. Reports must include a substantive L1/L2/L3 ceiling analysis and a **Ceiling Upgrade Roadmap** with 1–2 decisive, high-value calculations/analyses. Keep scientific judgment distinct from deterministic preflight alerts.

## Scope and limitations

The MVP supports \`.docx\` OOXML files. It does not render page images, validate journal-specific typography automatically, resolve DOI metadata online, interpret equations, or establish scientific correctness. Figure/table citation order, SI label matching, and abstract-number matching are deterministic heuristics and require reviewer confirmation. The parser intentionally has no third-party dependencies.

See \`tests/acceptance_criteria.md\` for the v2.0 Two-Pass and anti-boilerplate acceptance contract.
