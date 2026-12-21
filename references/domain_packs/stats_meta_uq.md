# Domain Pack — Statistical Modeling, Meta-analysis, and Uncertainty Quantification

Use this pack whenever a manuscript or proposal uses Bayesian inference, MCMC, survival/time-to-event analysis, literature-level statistical synthesis, causal language from observational comparisons, global sensitivity analysis (GSA), or formal uncertainty quantification. Apply only checks relevant to the actual estimator and claim; distinguish a missing diagnostic from evidence that a result is wrong.

## 1. Hierarchical Bayesian models and MCMC

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Hierarchical structure and partial pooling | Treating nested studies, batches, sites, or materials as independent; an over-flexible hierarchy absorbs between-study variation without enough groups. | Explicit likelihood and hierarchy; number of groups and observations per group; prior on variance components; identifiability checks; comparison with no-pooling and complete-pooling baselines. |
| Convergence and effective information | Reporting trace plots alone or treating a long chain as proof of convergence. | Rank-normalized split R-hat (normally near 1.00; justify any relaxed threshold); bulk and tail ESS; trace/rank plots; divergences, tree-depth hits, and BFMI diagnostics for HMC; chain count and warm-up policy. |
| Prior sensitivity and identification | Choosing priors after seeing the desired result; weakly identified parameters are presented as data-determined. | Prior provenance and predictive implications; prior-to-posterior comparison; sensitivity across defensible prior scales/families; posterior correlations and identifiability; disclose parameters dominated by priors. |
| Posterior predictive adequacy | Quoting posterior intervals while the model systematically misses tails, multimodality, censoring patterns, group variation, or temporal structure. | Posterior predictive checks (PPC) targeted to the actual claim; replicated-data diagnostics and discrepancy statistics; calibration/coverage where available; residual structure; out-of-sample predictive checks. |
| Model comparison and multiplicity | Treating small differences in WAIC/PSIS-LOO as decisive or ignoring influential observations. | PSIS-LOO with Pareto k diagnostics and refitting when required; uncertainty in ELPD differences; WAIC limitations; define the predictive unit (observation, study, or group); sensitivity to candidate-model set and multiplicity. |
| Truncation, separation, and overfitting | Truncating distributions or excluding inconvenient observations without quantifying tail effects; fitting many parameters to few groups/events. | Rationale for truncation and threshold; sensitivity to threshold and tail model; events/observations per effective parameter; regularization; prior predictive checks; held-out or externally validated performance. |

## 2. Censoring, competing risks, and survival data

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Censoring mechanism and proportion | Treating right-censored observations as ordinary failures or assuming censoring is non-informative without justification. | Number and proportion right-censored overall and by group; censoring reasons and follow-up distribution; explicit independent/non-informative censoring assumption; sensitivity to plausible informative-censoring mechanisms. |
| High-censoring identifiability | Estimating precise hazard, lifetime, or distribution-tail parameters when most observations are censored and follow-up does not constrain them. | Event count and event-time spread; parameter identifiability/posterior geometry; interval stability; simulation-based recovery at the observed censoring rate; disclose parameters not estimable from available follow-up. |
| Competing risks | Censoring an alternative failure mode as if it were independent loss to follow-up, biasing cause-specific or cumulative-incidence conclusions. | Enumerate failure modes; state whether cause-specific hazards or subdistribution estimands are used; cumulative incidence estimation; record whether alternative modes are absent, unobserved, or treated as competing events; sensitivity to missing-mode assumptions. |
| Missing failure-mode recording | Ignoring unrecorded degradation, protocol termination, or replacement events that may depend on the outcome. | Failure-mode ascertainment process; fraction with unknown cause; group-specific unknown-cause rate; competing-risk or bounds analysis; justify complete-case restrictions. |

## 3. Observational literature synthesis and causal boundaries

- Treat cross-paper synthesis as observational unless the source designs and estimand genuinely support causal identification. A pooled association is not automatically a **causal gain**.
- Audit comparability before pooling/ranking studies: current density, areal capacity/loading, electrolyte concentration, separator material/thickness, temperature, pressure, cell configuration, voltage window, formation protocol, rest time, cycle definition, failure criterion, and test duration as applicable.
- Build a study-level data table and report missingness, extraction rules, unit conversions, harmonization choices, and source-level uncertainty. Do not silently treat unreported conditions as matched.
- Separate within-study contrasts from between-study contrasts. Study identity, laboratory, protocol, publication year, and material selection can confound apparent performance differences.
- Prefer pre-specified moderators, multilevel meta-regression, and sensitivity analyses over post-hoc subgroup narratives. Report heterogeneity (for example, tau-squared, I-squared, prediction intervals) and publication-bias limitations where estimable.
- Where operating conditions are unmatched, phrase conclusions as associations or reported-performance differences under heterogeneous protocols. Do not attribute the difference to a material, mechanism, or intervention without a defensible causal design and confounder control.

## 4. Global sensitivity analysis (GSA) and uncertainty propagation

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Sobol / Saltelli design | Applying variance-based indices to dependent inputs or a design that violates estimator assumptions. | Input independence or an appropriate dependent-input method; Saltelli design and sample size; estimator/order; convergence of first- and total-order indices; bootstrap or replicate uncertainty. |
| Censored/high-censoring response regions | Computing Sobol indices on a censored response and interpreting them as though the latent response were fully observed. | Censoring threshold and rate over the input domain; distinguish latent from observed response; sensitivity to censoring mechanism; simulation/recovery checks; avoid treating unstable indices in high-censoring regions as reliable rankings. |
| Index validity and interpretation | Treating anomalies such as S_T > 1 as physical results, or ignoring the relationship between first- and total-order indices. | Verify estimator noise, finite-sample convergence, model stochasticity, and implementation; report uncertainty; investigate S_T > 1 and materially negative estimates rather than silently clipping them. |
| Prior/range dependence | Selecting parameter ranges to make one input appear dominant; reporting rankings without the assumed domain. | Scientific justification and provenance for each parameter interval/distribution; range-expansion/contraction sensitivity; alternative plausible priors; bind conclusions to the analyzed domain. |
| Extrapolation across operating regimes | Inferring global dominance from one operating point, material, or narrow neighborhood. | GSA across pre-specified regimes and operating windows; interaction effects; conditional/regime-specific indices; do not extrapolate a single-point ranking to all conditions. |
| Uncertainty propagation | Reporting a point prediction while omitting uncertainty in fitted parameters, model discrepancy, measurement, or cross-study extraction. | Separate parameter, observation, model-form, and data-harmonization uncertainty; propagation method; calibration/validation separation; prediction intervals and decision-threshold sensitivity. |

## Cross-cutting reviewer prompts

- Is the estimand explicit, and is it the quantity supported by the sampling/censoring design?
- Are posterior or sensitivity conclusions stable to defensible priors, model forms, input ranges, and censoring assumptions?
- Does the number of independent studies/groups/events support the hierarchy and parameter count?
- Are heterogeneous operating protocols being mistaken for a controlled comparison or causal effect?
- Are uncertainty intervals predictive for new studies/conditions, or only conditional on the fitted sample?
- Does a claimed global driver remain dominant across the stated domain, rather than at one selected operating point?

Every **Blocker/Major** derived from this pack must provide both Path A (a precise additional analysis/diagnostic and acceptance criterion) and Path B (a bounded claim that the available data can support).