"""Entry point for fetching Pokémon data from PokeAPI."""

import sys
import os

if __name__ == "__main__":
    from src.data import fetch_pokemon_from_github, check_data_quality
    
    # Create output directory
    os.makedirs("data", exist_ok=True)
    
    # Fetch data
    print("Fetching Pokémon data from GitHub cache...")
    
    df = fetch_pokemon_from_github(output_path="data/raw.csv")
    
    # Check quality
    if df is not None and len(df) > 0:
        check_data_quality(df)
        print("\n✓ Data saved to data/raw.csv")
    else:
        print("✗ Failed to fetch data")

