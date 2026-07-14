"""Visualization utilities for PCA analysis with dark theme support."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List
from matplotlib.patches import Patch, Ellipse


# ============================================================================
# DARK THEME CONFIGURATION
# ============================================================================

DARK_THEME = {
    "bg_color": "#0d1117",           # GitHub dark background
    "fg_color": "#c9d1d9",           # Light text
    "grid_color": "#30363d",         # Subtle grid
    "accent_color": "#58a6ff",       # Blue accent
    "success_color": "#3fb950",      # Green
    "danger_color": "#da3633",       # Red
    "warning_color": "#d29922",      # Orange
}


def apply_dark_theme(fig: plt.Figure, ax: plt.Axes) -> None:
    """
    Apply dark theme styling to matplotlib figure and axes.
    
    Args:
        fig: Matplotlib figure object.
        ax: Matplotlib axes object (or list of axes).
    """
    fig.patch.set_facecolor(DARK_THEME["bg_color"])
    
    # Handle single or multiple axes
    axes = ax if isinstance(ax, np.ndarray) else [ax]
    axes = axes.flatten() if hasattr(axes, 'flatten') else axes
    
    for axis in axes:
        axis.set_facecolor(DARK_THEME["bg_color"])
        axis.spines['bottom'].set_color(DARK_THEME["fg_color"])
        axis.spines['top'].set_color(DARK_THEME["bg_color"])
        axis.spines['right'].set_color(DARK_THEME["bg_color"])
        axis.spines['left'].set_color(DARK_THEME["fg_color"])
        
        axis.tick_params(colors=DARK_THEME["fg_color"], labelsize=10)
        axis.xaxis.label.set_color(DARK_THEME["fg_color"])
        axis.yaxis.label.set_color(DARK_THEME["fg_color"])
        axis.title.set_color(DARK_THEME["fg_color"])
        
        # Style legend if present - use framealpha for transparency
        if axis.get_legend():
            legend = axis.get_legend()
            # Set text color for legend
            plt.setp(legend.get_texts(), color=DARK_THEME["fg_color"])
            # Make legend semi-transparent to work with dark background
            try:
                legend.set_frame_on(True)
                legend.get_frame().set_linewidth(0)
                legend.get_frame().set_facecolor((0, 0, 0, 0))  # Transparent
            except:
                # Silently skip frame styling if it fails on this matplotlib version
                pass
        
        # Set grid colors
        axis.grid(True, alpha=0.2, color=DARK_THEME["grid_color"], linestyle=':')


# ============================================================================
# PLOTTING FUNCTIONS
# ============================================================================

def plot_scree(pca: object, max_components: int = 10, figsize: tuple = (10, 6),
               dark_theme: bool = True) -> plt.Figure:
    """
    Plot scree plot (explained variance by component).
    
    Args:
        pca: Fitted PCA object.
        max_components: Maximum components to display.
        figsize: Figure size.
        dark_theme: Apply dark theme if True.
    
    Returns:
        matplotlib Figure.
    """
    exp_var = pca.explained_variance_ratio_[:max_components]
    cum_exp_var = np.cumsum(exp_var)
    
    fig, ax = plt.subplots(figsize=figsize)
    
    xs = np.arange(1, len(exp_var) + 1)
    
    # Plot bars and line with better colors
    ax.bar(xs, exp_var, alpha=0.7, label="Individual Variance", 
           color=DARK_THEME["accent_color"])
    ax.plot(xs, cum_exp_var, marker='o', linewidth=2.5, markersize=7, 
            label="Cumulative Variance", color=DARK_THEME["success_color"])
    ax.axhline(y=0.7, color=DARK_THEME["warning_color"], linestyle='--', 
               linewidth=2, label="70% Threshold", alpha=0.8)
    
    # Labels and formatting
    ax.set_xlabel("Principal Component", fontsize=12, fontweight='bold')
    ax.set_ylabel("Explained Variance Ratio", fontsize=12, fontweight='bold')
    ax.set_title("Scree Plot: Explained Variance by Component", 
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xticks(xs)
    ax.legend(fontsize=10, loc='best', framealpha=0.95)
    
    if dark_theme:
        apply_dark_theme(fig, ax)
    
    plt.tight_layout()
    return fig


def plot_biplot(pc_scores: pd.DataFrame, loadings: pd.DataFrame, 
                metadata: pd.DataFrame, pca: object, color_by: str = "primary_type",
                figsize: tuple = (14, 10), dark_theme: bool = True) -> plt.Figure:
    """
    Plot biplot: PC1 vs PC2 with stat loading vectors.
    
    Args:
        pc_scores: PC scores DataFrame (PC1, PC2, ...).
        loadings: Loadings DataFrame (features × PCs).
        metadata: Metadata including color_by column.
        pca: Fitted PCA object (for variance info).
        color_by: Column name for color-coding.
        figsize: Figure size.
        dark_theme: Apply dark theme if True.
    
    Returns:
        matplotlib Figure.
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # Combine data
    data = pd.concat([pc_scores[["PC1", "PC2"]], metadata[[color_by]]], axis=1)
    
    # Define color mapping
    if color_by == "is_legendary":
        color_map = {False: DARK_THEME["accent_color"], True: DARK_THEME["danger_color"]}
        labels_unique = [False, True]
        colors = [color_map[x] for x in data[color_by]]
    else:
        unique_vals = sorted(data[color_by].unique())
        palette = sns.color_palette("husl", len(unique_vals))
        color_map = {val: palette[i] for i, val in enumerate(unique_vals)}
        colors = [color_map[x] for x in data[color_by]]
        labels_unique = unique_vals
    
    # Plot points
    ax.scatter(data["PC1"], data["PC2"], c=colors, alpha=0.6, s=60, 
               edgecolors=DARK_THEME["fg_color"], linewidth=0.5)
    
    # Plot loading vectors
    scale_factor = 3.5
    for feature in loadings.index:
        x_val = loadings.loc[feature, "PC1"] * scale_factor
        y_val = loadings.loc[feature, "PC2"] * scale_factor
        
        ax.arrow(0, 0, x_val, y_val,
                head_width=0.15, head_length=0.15, 
                fc=DARK_THEME["danger_color"], ec=DARK_THEME["danger_color"], 
                alpha=0.8, linewidth=2.5)
        
        ax.text(x_val * 1.2, y_val * 1.2, feature.upper(), 
               fontsize=11, fontweight='bold', ha='center', va='center',
               bbox=dict(boxstyle='round,pad=0.4', 
                        facecolor=DARK_THEME["warning_color"], 
                        alpha=0.7, edgecolor=DARK_THEME["fg_color"]))
    
    # Axes setup
    pc1_var = pca.explained_variance_ratio_[0]
    pc2_var = pca.explained_variance_ratio_[1]
    ax.set_xlabel(f"PC1 ({pc1_var:.1%} variance)", fontsize=12, fontweight='bold')
    ax.set_ylabel(f"PC2 ({pc2_var:.1%} variance)", fontsize=12, fontweight='bold')
    ax.set_title("Biplot: Pokémon Distribution in PCA Space", 
                fontsize=14, fontweight='bold', pad=15)
    
    # Zero lines
    ax.axhline(0, color=DARK_THEME["grid_color"], linewidth=1.5, alpha=0.6)
    ax.axvline(0, color=DARK_THEME["grid_color"], linewidth=1.5, alpha=0.6)
    
    # Legend
    legend_elements = [Patch(facecolor=color_map[label], 
                            label=str(label), 
                            edgecolor=DARK_THEME["fg_color"])
                      for label in labels_unique]
    ax.legend(handles=legend_elements, loc='best', fontsize=10, 
             title=color_by.replace('_', ' ').title(), title_fontsize=11)
    
    if dark_theme:
        apply_dark_theme(fig, ax)
    
    plt.tight_layout()
    return fig


def plot_correlation_heatmap(X_scaled: pd.DataFrame, figsize: tuple = (10, 8),
                             dark_theme: bool = True) -> plt.Figure:
    """
    Plot correlation heatmap of scaled stats with dark theme.
    
    Args:
        X_scaled: Scaled feature DataFrame.
        figsize: Figure size.
        dark_theme: Apply dark theme if True.
    
    Returns:
        matplotlib Figure.
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    corr = X_scaled.corr()
    
    # Use dark-friendly colormap
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, 
                square=True, ax=ax, cbar_kws={"label": "Correlation"},
                linewidths=0.5, linecolor=DARK_THEME["grid_color"])
    
    ax.set_title("Correlation Matrix: Pokémon Base Stats", 
                fontsize=14, fontweight='bold', pad=15)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    
    if dark_theme:
        apply_dark_theme(fig, ax)
    
    plt.tight_layout()
    return fig


def plot_distributions(df: pd.DataFrame, stat_cols: List[str], figsize: tuple = (14, 8),
                       dark_theme: bool = True) -> plt.Figure:
    """
    Plot distributions of raw stats.
    
    Args:
        df: DataFrame with stat columns.
        stat_cols: List of stat column names.
        figsize: Figure size.
        dark_theme: Apply dark theme if True.
    
    Returns:
        matplotlib Figure.
    """
    fig, axes = plt.subplots(2, 3, figsize=figsize)
    axes = axes.flatten()
    
    colors = [DARK_THEME["accent_color"], DARK_THEME["success_color"],
              DARK_THEME["warning_color"], DARK_THEME["danger_color"],
              "#8957e5", "#0969da"]
    
    for i, col in enumerate(stat_cols):
        ax = axes[i]
        data = df[col].dropna()
        
        ax.hist(data, bins=20, alpha=0.8, color=colors[i % len(colors)], 
               edgecolor=DARK_THEME["fg_color"], linewidth=1)
        ax.set_xlabel(col.replace('_', ' ').title(), fontsize=11, fontweight='bold')
        ax.set_ylabel("Frequency", fontsize=11, fontweight='bold')
        ax.set_title(f"Distribution: {col.upper()}", fontsize=12, fontweight='bold')
    
    fig.suptitle("Pokémon Base Stat Distributions", fontsize=14, fontweight='bold', y=1.00)
    
    if dark_theme:
        apply_dark_theme(fig, axes)
    
    plt.tight_layout()
    return fig
