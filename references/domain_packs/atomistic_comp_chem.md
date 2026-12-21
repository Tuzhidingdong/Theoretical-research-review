# Domain Pack — Atomistic and Computational Chemistry

Use this pack with the four-gate core framework. For every applicable method, record both the **typical trap** and the **evidence that must be checked**. Explain why a check is relevant to the claimed observable; do not mechanically apply irrelevant items.

## 1. DFT / electronic structure

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Functional and dispersion | Treating semi-local GGA as quantitatively reliable for weak adsorption, layered materials, or water/interface interactions without dispersion; selecting a functional because it reproduces the target. | Functional rationale tied to the observable; dispersion correction and damping/version; representative benchmark against higher-level or trusted data; sensitivity of key energy differences and structures. |
| Solvation and interface water | Assuming implicit dielectric captures hydrogen bonding, interfacial orientation, proton transfer, or water networks; using one frozen water arrangement as an ensemble. | Explicit/implicit model description; number and diversity of solvent configurations; interface-water sampling; comparisons of relevant configurations; rationale for omitted explicit water/electrochemical environment. |
| Reference states and energy baselines | Comparing total energies across systems with different atom counts, charge, composition, spin, cell, or chemical-potential reference; inconsistent adsorption/formation-energy definitions. | Balanced reaction equations; consistent reference states; chemical potentials and sign conventions; charge/spin/composition checks; uncertainty in reference choice. |
| Spin and strong correlation (+U) | Ignoring spin polarization or magnetic order; applying Hubbard U without provenance; tuning U to fit the desired conclusion. | Tested spin states/magnetic configurations; U source or independent calibration; sensitivity across defensible U values; occupation/localization evidence; comparison to an appropriate reference. |
| Numerical convergence | Reporting one cutoff/k-point/vacuum setting without showing it resolves the target property; insufficient slab thickness or dipole treatment. | Observable-specific cutoff and k-point convergence; vacuum/slab-thickness tests; dipole correction where applicable; force thresholds; residual uncertainty compared with claimed effect. |
| Free energy and electrochemistry | Equating 0 K electronic energy with a free-energy barrier; omitting ZPE/entropy; inconsistent CHE reference, pH, potential, solvation, or field conventions. | ZPE and entropy provenance; vibrational treatment and approximations; CHE equation/reference/sign convention; pH/electrode-potential window; solvation/field assumptions; sensitivity of energetic ordering. |

## 2. Molecular dynamics (AIMD / classical MD)

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Sampling and relaxation | Treating a short trajectory or unrelaxed initial structure as equilibrium; inferring a rare event from one occurrence. | Equilibration protocol; production trajectory length; observable time series and stationarity; autocorrelation/effective sample size; independent replicas or initial conditions; uncertainty and rare-event caveats. |
| Finite-size effects | A small periodic cell artificially correlates adsorbates, water networks, defects, or charge distributions. | Cell-size comparison or finite-size estimate; lateral coverage and image distances; slab thickness; sensitivity of structure/energetics to cell size. |
| Ensemble and thermostat/barostat | Ensemble or thermostat distorts target dynamics; overly aggressive coupling; inappropriate pressure control for slab/interface systems. | Ensemble justification; thermostat/barostat type and parameters; timestep; temperature/pressure distributions; energy drift and conserved quantities; controls showing observable is not an artifact. |
| Interface/electrolyte simplification | Ignoring concentration, counterions, external field, electrode charge, reconstruction, or passivation while claiming realistic interfacial behavior. | Composition/concentration; boundary conditions and charge compensation; applied-field/electrode model; environmental sensitivity; order-of-magnitude argument for omitted transport/passivation/solvent effects. |
| Statistical reliability | Reporting a representative snapshot or mean without uncertainty; treating correlated frames as independent samples. | Block averages, confidence intervals, autocorrelation; independent trajectories; event counts; analysis-window stability; reproducible structural definitions. |

## 3. Machine-learning interatomic potentials (MLIP, including MACE)

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Training coverage and OOD risk | Training only on equilibrium structures while applying the model to defects, transition states, unusual coordination, charged species, interfaces, or high temperatures. | Coverage map by composition, coordination, geometry, phase, and thermodynamic condition; train/validation/test separation; extrapolation diagnostics; uncertainty/OOD screening and rejection policy. |
| Energy and force accuracy | Quoting energy MAE alone while forces or local environments relevant to dynamics are inaccurate; aggregate error hides high-error subsets. | Energy and force errors separately; per-element/per-environment distributions; maximum and percentile errors; error on target observables/configurations; consistent DFT reference settings. |
| Ranking inversion | Similar average errors conceal reversal in relative stability of key intermediates, adsorption sites, phases, transition structures, or pathways. | Direct rank-correlation and pairwise energy-difference checks on critical configurations; identify inversions; compare pathway/phase ordering to independent DFT calculations. |
| Independent validation | Evaluating on near-duplicates or training-adjacent structures and calling it external validation. | Structure-level deduplication; held-out compositions/configurations/conditions; independent DFT references; validation-set provenance; no test-set leakage into model selection. |

## 4. Microkinetics, thermodynamics, continuum models, and multiscale bridges

| Review dimension | Typical trap | Must-check evidence |
|---|---|---|
| Conservation laws | Reaction network violates mass, charge, site, or species conservation; inconsistent stoichiometry or boundary fluxes. | Explicit stoichiometric matrix and balance checks; site/charge bookkeeping; numerical residuals; limiting-case tests. |
| Parameter independence | Rate constants, transfer coefficients, adsorption energies, or transport parameters are tuned until the model matches the target, then treated as predictive. | Parameter source/provenance; independently fixed values; identifiable parameter combinations; calibration/validation separation; uncertainty propagation; blind/forward tests. |
| Omitted processes and scale estimates | Omitting electromigration, mass transfer, thermal gradients, passivation, phase change, or transport limitations without showing they are negligible. | Order-of-magnitude/time-scale analysis; dimensionless groups; regime map; sensitivity to plausible omitted terms; explicit domain where the approximation holds. |
| Cross-scale coupling | Passing values between atomistic, kinetic, and continuum models without unit, uncertainty, state, or convention checks. | Interface variables and units; mapping equations; parameter provenance; uncertainty propagation; scale-bridging assumptions; validation at scale interfaces; clear distinction between calibrated and predicted quantities. |

## Cross-cutting reviewer prompts

- Does the quoted numerical precision exceed the method's demonstrated accuracy?
- Are comparisons made on commensurate thermodynamic and reference-state bases?
- Could a reasonable alternative model reverse the key ordering or mechanism?
- Is the strongest statement supported by the weakest link in the evidence chain?
- Can the conclusion be narrowed to a defensible system/condition boundary if additional computation is not performed?

Every **Blocker/Major** derived from this pack must still provide both Path A (specific additional calculation/benchmark/sensitivity analysis) and Path B (precise narrowing of the claim).