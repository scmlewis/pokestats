## PCA Analysis of Pokémon Base Stats — Revised Plan

Purpose: produce a reproducible, interpretable PCA analysis of Pokémon base stats (default Gen 1–9), with clear preprocessing decisions, validation checks, and deliverables (notebook + lightweight scripts).

### Goals
- Explain major axes of variation among Pokémon using PCA.
- Provide visual archetype maps (biplot + overlays) and optional clustering of roles.
- Ensure results are reproducible and robust across generation subsets and alternate-forms handling.

### Scope & Assumptions
- Input: canonical base stats per Pokémon row including metadata: `primary_type`, `secondary_type` (optional), `generation`, `is_legendary`, `form_name`.
- Default stats: the six base stats: $HP$, $Attack$, $Defense$, $Sp.\\,Atk$, $Sp.\\,Def$, $Speed$.
- Default generations: Gen 1–9 (configurable via CLI/notebook parameter).
- Alternate forms (Mega, Gmax, regional) are included as separate rows by default, with an option to aggregate at species level.

### Deliverables
- `plan.md` (this file) — revised plan and acceptance criteria.
- `notebooks/pca_analysis.ipynb` — documented exploratory analysis producing final figures.
- `src/data.py` — ingestion & canonicalization helpers.
- `src/preprocess.py` — scalers, feature engineering, aggregation utilities.
- `src/pca_analysis.py` — PCA run, explained variance, export PC scores/loadings.
- `src/visualize.py` — plotting utilities for biplot, scree, per-type centroids, and optional interactive Plotly/Streamlit view.
- `data/raw.csv` — canonical raw table (or script to fetch from PokeAPI).
- `requirements.txt` and `README.md` with run instructions.

### Detailed Steps
1) Data acquisition
    - Primary sources: PokeAPI (programmatic) or vetted Kaggle CSV (document dataset ID + timestamp).
    - Collect metadata: `id`, `name`, `generation`, `primary_type`, `secondary_type`, `is_legendary`, `form_name`.

2) Data cleaning & canonicalization
    - Deduplicate and normalize names, ensure numeric stats are ints, detect and document missing values.
    - Decision toggle: include alternate forms as separate rows (default) or collapse by species (aggregation functions: max, mean, or base form only).

3) Feature selection & engineering
    - Keep six core stats and compute `StatTotal` = sum of the six.
    - Add boolean flags for `is_legendary`, `has_alt_form`, and generation buckets.

4) Scaling (required for PCA)
    - Default: Z-score standardization (StandardScaler). Show formula: $z = \\\frac{x-\\\mu}{\\\sigma}$.
    - Option: `RobustScaler` for heavy outliers, `MinMaxScaler` only for visualization needs.
    - Persist scaler parameters to allow consistent transform on new data.

5) Exploratory data analysis (pre-PCA)
    - Univariate distributions of each stat, boxplots per generation/type.
    - Correlation matrix and heatmap to confirm collinearity structure.

6) PCA computation
    - Use `sklearn.decomposition.PCA` (whiten=False) on standardized stats.
    - Save: explained variance per PC, component loadings, PC scores for each Pokémon.
    - Produce Scree Plot and cumulative variance plot; recommend retaining components explaining >=70% cumulative variance (document choice if threshold not met).

7) Visualization
    - 2D biplot: PC1 vs PC2 with stat loadings as arrows; color-code points by `primary_type` and overlay `is_legendary` markers.
    - Additional views: PC1 vs PC3 where helpful; per-generation facet plots.
    - Produce a loadings table (sorted by absolute loading) to interpret PCs (e.g., PC1 ≈ StatTotal/Power, PC2 ≈ Physical vs Special or Speed vs Bulk).

8) Archetype discovery (optional)
    - Run `KMeans` and/or `GaussianMixture` on PCA-transformed data (2–3 PCs suggested).
    - Use Silhouette and Calinski-Harabasz indices to evaluate cluster quality and stability across random seeds.
    - Map clusters back to species and summarize typical roles (centroid stats and representative Pokémon).

9) Validation & robustness checks
    - Generation-sliced PCA: run PCA per generation and compare loadings using Procrustes or sign/alignment normalization.
    - Sensitivity to scaling: compare results using `StandardScaler` vs `RobustScaler`.
    - Reproducibility: package random seeds, save fitted PCA and scalers, and include sample unit tests for ingestion.

10) Reporting & reproducibility
    - Save figures (PNG/SVG) and a CSV of PC scores + metadata for downstream analysis.
    - Provide `README.md` with exact commands to reproduce: `pip install -r requirements.txt` and `python -m src.pca_analysis --input data/raw.csv`.

### Acceptance Criteria
- Notebook runs end-to-end and produces biplot + scree plot without manual edits.
- A saved `outputs/pc_scores.csv` containing PC1..PCn and explained variance metadata.
- Explained variance by first two PCs documented; target >= 70% OR a written rationale if lower.
- At least one robustness check completed (per-generation comparison or alternative scaler).

### Decisions Needed (pick defaults or request changes)
- Alternate forms handling: (A) separate rows [default], (B) collapse to species-level averages, or (C) collapse to base forms only.
- Generations to include: default `1-9` (accept `--gens` filter).
- Scaling method: `standard` (Z-score) [default] or `robust`.
- Clustering: optional; enable via `--cluster` flag (default off).

### Time & Effort Estimate
- Quick prototype (notebook + figures): 1–2 days.
- Production pipeline (scripts, tests, README): 3–7 days depending on interactivity and polish.

### Risks & Gaps Addressed
- Alternate-forms and generation differences explicitly enumerated (previous plan omitted this).
- Reproducibility: persist scalers/PCA artifacts and provide run commands.
- Validation: added stability checks and acceptance thresholds.

### Next steps (recommended)
1. Confirm decisions in "Decisions Needed" (forms handling, gens scope, scaler).
2. I will implement the prototype notebook and minimal `src/` helpers and run the notebook to verify outputs.
3. Add unit tests for ingestion and basic schema checks.

---

If you'd like, I can now (a) lock the decisions with sensible defaults and generate the prototype notebook, or (b) only commit `plan.md` changes and wait for your choices. Tell me which option you prefer.
