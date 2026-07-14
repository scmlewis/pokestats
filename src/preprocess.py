"""Preprocessing utilities for PCA analysis."""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, RobustScaler
from typing import Tuple, Optional


def prepare_features(df: pd.DataFrame, stat_cols: Optional[list] = None) -> pd.DataFrame:
    """
    Prepare feature matrix for PCA.
    
    Args:
        df: Input DataFrame with Pokémon data.
        stat_cols: List of stat column names. Default: the six base stats.
    
    Returns:
        DataFrame with selected stats, NaN rows removed.
    """
    if stat_cols is None:
        stat_cols = ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]
    
    # Select only stat columns and drop rows with missing values
    X = df[stat_cols].copy()
    X = X.dropna()
    
    print(f"Features prepared: {X.shape[0]} samples × {X.shape[1]} features")
    print(f"Removed {len(df) - len(X)} rows with missing stats")
    
    return X


def scale_features(X: pd.DataFrame, method: str = "standard", fit: bool = True, scaler=None) -> Tuple[pd.DataFrame, object]:
    """
    Scale features for PCA.
    
    Args:
        X: Feature DataFrame.
        method: "standard" (Z-score) or "robust".
        fit: If True, fit scaler; if False, use provided scaler.
        scaler: Fitted scaler object (used if fit=False).
    
    Returns:
        (scaled DataFrame, fitted scaler)
    """
    if fit:
        if method == "standard":
            scaler = StandardScaler()
        elif method == "robust":
            scaler = RobustScaler()
        else:
            raise ValueError(f"Unknown scaler: {method}")
        
        X_scaled = scaler.fit_transform(X)
    else:
        if scaler is None:
            raise ValueError("scaler must be provided if fit=False")
        X_scaled = scaler.transform(X)
    
    X_scaled_df = pd.DataFrame(X_scaled, columns=X.columns, index=X.index)
    print(f"Scaled using {method} scaler")
    print(f"  Mean: {X_scaled_df.mean().values}")
    print(f"  Std:  {X_scaled_df.std().values}")
    
    return X_scaled_df, scaler

