import traceback

try:
    import sys
    sys.path.insert(0, '.')

    from src.data import load_pokemon_csv
    from src.preprocess import prepare_features, scale_features
    from src.pca_analysis import compute_pca
    from src.visualize import plot_scree
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    df = load_pokemon_csv('data/raw.csv')
    stat_cols = ['hp', 'attack', 'defense', 'sp_atk', 'sp_def', 'speed']
    X = prepare_features(df, stat_cols)
    X_scaled, scaler = scale_features(X)
    pca, X_pca, loadings = compute_pca(X_scaled, n_components=6)

    fig = plot_scree(pca, max_components=6, figsize=(8,5), dark_theme=True)
    fig.savefig('outputs/test_scree.png', dpi=150, bbox_inches='tight')
    print('Saved outputs/test_scree.png')

except Exception as e:
    print('ERROR during test:')
    traceback.print_exc()
    raise
