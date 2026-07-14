# PCA Analysis of Pokémon Base Stats

A reproducible, end-to-end PCA analysis of Pokémon base stats (Generations 1–9) with visualization and optional clustering.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Fetch the data (optional, uses PokeAPI):**
   ```bash
   python scripts/fetch_pokemon_data.py
   ```
   This saves to `data/raw.csv`. Alternatively, provide your own `data/raw.csv`.

3. **Run the notebook:**
   ```bash
   jupyter notebook notebooks/pca_analysis.ipynb
   ```

## Project Structure

```
.
├── src/
│   ├── data.py                        # Data acquisition & loading
│   ├── preprocess.py                  # Scaling & normalization
│   ├── pca_analysis.py                # PCA computation & export
│   ├── visualize.py                   # Matplotlib plotting utilities
│   └── interactive_visualizations.py  # Plotly interactive plots
├── notebooks/
│   └── pca_analysis.ipynb             # Full exploratory analysis & visualizations
├── scripts/
│   ├── fetch_pokemon_data.py          # Standalone data fetcher
│   ├── quick_analysis.py              # Quick PCA summary
│   └── regenerate_interactive_plot.py # Regenerate interactive HTML
├── data/
│   └── raw.csv                        # Raw Pokémon data (auto-generated)
├── outputs/
│   ├── pc_scores.csv                  # PC scores & metadata
│   ├── loadings.csv                   # Feature loadings on PCs
│   └── explained_variance.csv         # Variance explanation per component
├── requirements.txt                   # Python dependencies
└── plan.md                            # Project plan & acceptance criteria
```

## Default Settings

- **Data source:** PokeAPI (auto-fetched) or `data/raw.csv`
- **Generations:** 1–9 (includes all Pokémon)
- **Alternate forms:** Included as separate rows [default: yes]
- **Features:** HP, Attack, Defense, Sp. Atk, Sp. Def, Speed (6 base stats)
- **Scaling:** Z-score normalization (StandardScaler)
- **Projection:** 2D PCA (PC1 vs PC2)
- **Coloring:** Primary type with legendary status overlay

## Outputs

### Figures
- **Scree Plot:** Explained variance per component (target: ≥70% in first 2 components)
- **Biplot:** Pokémon in PC2D space with stat loading vectors
- **Correlation Heatmap:** Stat collinearity (justifies PCA)
- **Stat Distributions:** Univariate histograms

### Data Exports
- `pc_scores.csv`: PC1–PCn scores for each Pokémon + metadata (type, generation, legendary status)
- `loadings.csv`: Feature loadings on each PC (interpret PC meanings)
- `explained_variance.csv`: Variance explained by each component

## Interpretation Guide

### Principal Components
- **PC1:** Usually "Overall Power" or Stat Total (positively loads all stats)
- **PC2:** Usually "Specialization" (e.g., Physical Bulk vs Special, Speed vs Tanking)

### Biplot Reading
- Points near a stat vector → specialized in that stat
- Far from origin → high overall stats (legendary candidates)
- Clustering by color → potential type-stat associations

## Assumptions & Decisions

1. **Alternate forms:** Mega evolutions, regional forms, Gigantamax are rows in the dataset.
   - To collapse to base forms: modify `src/data.py` to use `aggregate_to_base_form()`.

2. **Missing values:** Rows with missing stats are dropped before PCA.

3. **Outliers:** StandardScaler is used; switch to `RobustScaler` if outliers dominate.

4. **Random seed:** Set in notebook for reproducibility; adjust as needed.

## Validation Checklist

- [ ] Notebook runs end-to-end without errors.
- [ ] Scree plot shows ≥70% cumulative variance in first 2 PCs.
- [ ] Biplot displays Pokémon points and stat vectors clearly.
- [ ] `outputs/pc_scores.csv` and `outputs/loadings.csv` are generated.
- [ ] Type-based color coding reveals any natural type-stat associations.
- [ ] Legendary Pokémon cluster toward high-variance regions.

## Contact & Notes

- Data source: [PokeAPI](https://pokeapi.co/) (public, no authentication required)
- Tested with: Python 3.14+, pandas 2.1+, scikit-learn 1.3+
- Last updated: April 2026

---

For detailed methodology, see `plan.md`.
