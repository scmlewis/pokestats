#!/usr/bin/env python
"""
Regenerate the interactive type standings plot with corrected quadrant labels.
"""

import sys
import os
sys.path.insert(0, os.path.abspath('..'))

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

from src.data import load_pokemon_csv
from src.preprocess import prepare_features, scale_features
from src.pca_analysis import compute_pca, get_pc_scores, summarize_loadings
from src.interactive_visualizations import create_type_standings_interactive

# Load and prepare data
print("Loading data...")
df = load_pokemon_csv('../data/raw.csv')
X = prepare_features(df); stat_cols = ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]
X_scaled, scaler = scale_features(X)

# Compute PCA
print("Computing PCA...")
pca, X_pca, loadings = compute_pca(X_scaled, n_components=6)
loading_summary = summarize_loadings(loadings, n_components=6)

# Get PC scores and metadata
print("Preparing visualization data...")
pc_scores = get_pc_scores(X_pca, n_components=2)
metadata = df.loc[X_scaled.index, ['name', 'generation', 'primary_type', 'is_legendary']].copy()
metadata.index = pc_scores.index

# Combine data for plotting
plot_data = pd.concat([pc_scores, metadata], axis=1)

# Compute type centroids
type_centroids = plot_data.groupby('primary_type').agg({
    'PC1': ['mean', 'std'],
    'PC2': ['mean', 'std'],
    'is_legendary': 'sum',
    'name': 'count'
}).reset_index()

type_centroids.columns = ['primary_type', 'PC1_mean', 'PC1_std', 'PC2_mean', 'PC2_std', 'is_legendary', 'count']
type_centroids.set_index('primary_type', inplace=True)

# Create interactive plot with corrected quadrant labels
print("Creating interactive type standings plot...")
fig = create_type_standings_interactive(
    plot_data=plot_data,
    type_centroids=type_centroids,
    pca=pca,
    output_path='../outputs/05_type_standings_interactive.html'
)

print("\n✅ Interactive plot regenerated with corrected quadrant labels!")
print("   Bottom-right (Strong + Tank): Now correctly labeled 'Powerhouses Tank Focused'")
print("   Top-left (Weak + Speed): Now correctly labeled 'Underdogs Speed Focused'")
