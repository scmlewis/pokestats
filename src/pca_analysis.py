"""PCA computation and analysis."""

import pandas as pd
import numpy as np
from sklearn.decomposition import PCA as SklearnPCA
from typing import Tuple, Optional


def compute_pca(X_scaled: pd.DataFrame, n_components: int = 2) -> Tuple[object, np.ndarray, pd.DataFrame]:
    """
    Compute PCA on scaled features.
    
    Args:
        X_scaled: Scaled feature DataFrame.
        n_components: Number of components to keep (default: 2).
    
    Returns:
        (fitted PCA object, PC scores array, loadings DataFrame)
    """
    pca = SklearnPCA(n_components=None)  # Fit all to analyze variance
    pca.fit(X_scaled)
    
    # Transform to PC space
    X_pca = pca.transform(X_scaled)
    
    # Explained variance
    exp_var = pca.explained_variance_ratio_
    cum_exp_var = np.cumsum(exp_var)
    
    print(f"\nPCA Results:")
    print(f"  Input shape: {X_scaled.shape}")
    print(f"  Explained variance by component:")
    for i in range(min(5, len(exp_var))):
        print(f"    PC{i+1}: {exp_var[i]:.4f} ({cum_exp_var[i]:.4f} cumulative)")
    
    target_var = cum_exp_var[min(n_components, len(cum_exp_var)) - 1]
    print(f"\n  First {n_components} components explain {target_var:.2%} of variance")
    
    # Loadings: each row is a feature, columns are PCs
    loadings = pd.DataFrame(
        pca.components_.T,
        columns=[f"PC{i+1}" for i in range(pca.components_.shape[0])],
        index=X_scaled.columns
    )
    
    return pca, X_pca, loadings


def get_pc_scores(X_pca: np.ndarray, n_components: int = 2) -> pd.DataFrame:
    """
    Extract PC scores as DataFrame.
    
    Args:
        X_pca: Full PCA-transformed array.
        n_components: Number of components to retain.
    
    Returns:
        DataFrame with first n_components columns.
    """
    return pd.DataFrame(
        X_pca[:, :n_components],
        columns=[f"PC{i+1}" for i in range(n_components)]
    )


def summarize_loadings(loadings: pd.DataFrame, n_components: int = 2) -> pd.DataFrame:
    """
    Summarize PC loadings and interpretation.
    
    Args:
        loadings: Loadings DataFrame (features × PCs).
        n_components: Number of components to summarize.
    
    Returns:
        Summary DataFrame: PC1..PCn and absolute value rankings.
    """
    summary = []
    for i in range(n_components):
        pc_col = f"PC{i+1}"
        loads = loadings[pc_col].abs().sort_values(ascending=False)
        summary.append({
            "Component": pc_col,
            "Top Features": ", ".join(loads.head(3).index.tolist()),
            "Top Loadings": ", ".join([f"{x:.3f}" for x in loadings.loc[loads.head(3).index, pc_col]])
        })
    
    return pd.DataFrame(summary)


def export_results(pca: object, X_pca: np.ndarray, loadings: pd.DataFrame, 
                   pc_scores_df: pd.DataFrame, metadata: pd.DataFrame, output_dir: str) -> None:
    """
    Export PCA results to CSV and numpy files.
    
    Args:
        pca: Fitted PCA object.
        X_pca: Full PCA-transformed array.
        loadings: Loadings DataFrame.
        pc_scores_df: PC scores DataFrame.
        metadata: Metadata (name, type, generation, is_legendary).
        output_dir: Output directory path.
    """
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    # PC scores with metadata
    output_df = pd.concat([pc_scores_df, metadata], axis=1)
    output_df.to_csv(f"{output_dir}/pc_scores.csv", index=False)
    print(f"Saved PC scores to {output_dir}/pc_scores.csv")
    
    # Loadings
    loadings.to_csv(f"{output_dir}/loadings.csv")
    print(f"Saved loadings to {output_dir}/loadings.csv")
    
    # Explained variance
    exp_var_df = pd.DataFrame({
        "PC": [f"PC{i+1}" for i in range(len(pca.explained_variance_ratio_))],
        "Explained Variance": pca.explained_variance_ratio_,
        "Cumulative Variance": np.cumsum(pca.explained_variance_ratio_)
    })
    exp_var_df.to_csv(f"{output_dir}/explained_variance.csv", index=False)
    print(f"Saved explained variance to {output_dir}/explained_variance.csv")
