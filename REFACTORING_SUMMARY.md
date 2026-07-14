# Visualization Refactoring Summary

## What Changed

Visualization code was extracted from the notebook into reusable modules with a consistent dark theme.

### Files
| File | Purpose |
|------|---------|
| `src/visualize.py` | Matplotlib plots (scree, biplot, heatmap, distributions) |
| `src/interactive_visualizations.py` | Plotly plots (type standings, 3D PCA) |

### Dark Theme
GitHub-inspired palette applied to all plots:
- Background: `#0d1117`, Text: `#c9d1d9`, Grid: `#30363d`
- Accent: `#58a6ff`, Success: `#3fb950`, Danger: `#da3633`, Warning: `#d29922`

### Usage
```python
from src.visualize import plot_scree, plot_biplot
fig = plot_scree(pca, dark_theme=True)

from src.interactive_visualizations import create_type_standings_interactive
fig = create_type_standings_interactive(plot_data, type_centroids, pca)
```

### Theme toggle
All functions accept `dark_theme=True/False`. To restyle an existing figure:
```python
from src.visualize import apply_dark_theme
apply_dark_theme(fig, ax)
```
