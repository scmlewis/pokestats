import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
import sys
sys.path.insert(0, '.')
from src.data import load_pokemon_csv
from src.preprocess import prepare_features, scale_features
from src.pca_analysis import compute_pca, get_pc_scores

df = load_pokemon_csv('data/raw.csv')
stat_cols = ['hp', 'attack', 'defense', 'sp_atk', 'sp_def', 'speed']
X = prepare_features(df, stat_cols)
X_scaled, scaler = scale_features(X)
pca, X_pca, loadings = compute_pca(X_scaled, n_components=6)

print('='*70)
print('PC LOADINGS (Feature contributions)')
print('='*70)
print(loadings[['PC1', 'PC2', 'PC3']].round(4).to_string())

print('\n' + '='*70)
print('VARIANCE EXPLAINED')
print('='*70)
for i, var in enumerate(pca.explained_variance_ratio_[:4], 1):
    cumsum = np.cumsum(pca.explained_variance_ratio_)
    print(f'  PC{i}: {var*100:.2f}% (Cumulative: {cumsum[i-1]*100:.2f}%)')

pc_scores_2d = get_pc_scores(X_pca, n_components=2)
pc_scores_3d = X_pca[:, 2]
metadata = df.loc[X_scaled.index, ['name', 'generation', 'primary_type', 'is_legendary']].copy()
metadata.index = pc_scores_2d.index
plot_data = pd.concat([pc_scores_2d, metadata], axis=1)
plot_data['PC3'] = pc_scores_3d

type_centroids = plot_data.groupby('primary_type').agg({
    'PC1': ['mean', 'count'],
    'PC2': ['mean'],
    'PC3': ['mean'],
    'is_legendary': 'sum'
}).round(3)
type_centroids.columns = ['PC1_mean', 'count', 'PC2_mean', 'PC3_mean', 'legendaries_count']

print('\n' + '='*70)
print('TOP 5 POWERHOUSE TYPES (High PC1)')
print('='*70)
top5 = type_centroids.sort_values('PC1_mean', ascending=False).head(5)
for i, (typ, row) in enumerate(top5.iterrows(), 1):
    print(f'{i}. {typ.upper():12} | PC1={row["PC1_mean"]:+.3f} | Count={int(row["count"]):2d} | Legendaries={int(row["legendaries_count"])}')

print('\n' + '='*70)
print('LOWEST 3 TYPES (Low PC1 - Underdogs)')
print('='*70)
low3 = type_centroids.sort_values('PC1_mean').head(3)
for i, (typ, row) in enumerate(low3.iterrows(), 1):
    print(f'{i}. {typ.upper():12} | PC1={row["PC1_mean"]:+.3f} | Count={int(row["count"]):2d} | Legendaries={int(row["legendaries_count"])}')

print('\n' + '='*70)
print('KEY TYPE POSITIONS IN 3D SPACE')
print('='*70)
dragon_row = type_centroids.loc['dragon']
grass_row = type_centroids.loc['grass']
water_row = type_centroids.loc['water']
psychic_row = type_centroids.loc['psychic']
steel_row = type_centroids.loc['steel']

print(f"\nDRAGON  | PC1={dragon_row['PC1_mean']:+.3f} PC2={dragon_row['PC2_mean']:+.3f} PC3={dragon_row['PC3_mean']:+.3f} | Count={int(dragon_row['count']):2d}")
print(f"GRASS   | PC1={grass_row['PC1_mean']:+.3f} PC2={grass_row['PC2_mean']:+.3f} PC3={grass_row['PC3_mean']:+.3f} | Count={int(grass_row['count']):2d}")
print(f"WATER   | PC1={water_row['PC1_mean']:+.3f} PC2={water_row['PC2_mean']:+.3f} PC3={water_row['PC3_mean']:+.3f} | Count={int(water_row['count']):2d}")
print(f"PSYCHIC | PC1={psychic_row['PC1_mean']:+.3f} PC2={psychic_row['PC2_mean']:+.3f} PC3={psychic_row['PC3_mean']:+.3f} | Count={int(psychic_row['count']):2d}")
print(f"STEEL   | PC1={steel_row['PC1_mean']:+.3f} PC2={steel_row['PC2_mean']:+.3f} PC3={steel_row['PC3_mean']:+.3f} | Count={int(steel_row['count']):2d}")

print('\n' + '='*70)
print('SPEEDSTERS vs TANKS (by PC2)')
print('='*70)
speedsters = type_centroids.sort_values('PC2_mean', ascending=False).head(3)
tanks = type_centroids.sort_values('PC2_mean').head(3)

print('\nTop Speedsters (Positive PC2):')
for typ, row in speedsters.iterrows():
    print(f'  {typ.upper():12} PC2={row["PC2_mean"]:+.3f}')

print('\nTop Tanks (Negative PC2):')
for typ, row in tanks.iterrows():
    print(f'  {typ.upper():12} PC2={row["PC2_mean"]:+.3f}')
