"""Data acquisition and loading utilities for Pokémon stats."""

import json
import pandas as pd
import requests
from pathlib import Path
from typing import Optional, List


_POKEMON_GENERATION_RANGES = [
    (151, 1), (251, 2), (386, 3), (493, 4), (649, 5),
    (721, 6), (809, 7), (898, 8), (1025, 9),
]


def _determine_generation(pokemon_id: int) -> int:
    """Determine generation from Pokemon ID."""
    for max_id, gen in _POKEMON_GENERATION_RANGES:
        if pokemon_id <= max_id:
            return gen
    return 9


def _fetch_species_legendary(pokemon_id: int) -> bool:
    """Query pokemon-species endpoint for legendary/mythical status."""
    try:
        resp = requests.get(
            f"https://pokeapi.co/api/v2/pokemon-species/{pokemon_id}",
            timeout=5,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("is_legendary", False) or data.get("is_mythical", False)
    except Exception:
        pass
    return False


def fetch_pokemon_from_pokeapi(
    generations: Optional[List[int]] = None,
    output_path: Optional[str] = None,
    fetch_legendary: bool = True,
) -> pd.DataFrame:
    """
    Fetch Pokemon base stats from PokeAPI (Gen 1-9, ~1025 Pokemon).

    Args:
        generations: Generation numbers to include (1-9). Default: all.
        output_path: Optional path to save the CSV.
        fetch_legendary: If True, query pokemon-species for legendary/mythical status.

    Returns:
        DataFrame with columns: id, name, generation, primary_type, secondary_type,
                                is_legendary, form_name, hp, attack, defense,
                                sp_atk, sp_def, speed, stat_total
    """
    import time

    if generations is None:
        generations = list(range(1, 10))

    base_url = "https://pokeapi.co/api/v2"
    pokemon_list = []

    print(f"Fetching Pokemon data for generations {generations}...")

    try:
        offset = 0
        limit = 100
        processed = set()

        while True:
            url = f"{base_url}/pokemon?limit={limit}&offset={offset}"
            print(f"  Fetching pokemon batch offset={offset}...")

            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            if not data.get("results"):
                break

            for pokemon_ref in data["results"]:
                pokemon_url = pokemon_ref["url"]

                try:
                    poke_resp = requests.get(pokemon_url, timeout=10)
                    poke_resp.raise_for_status()
                    poke_data = poke_resp.json()

                    pokemon_id = poke_data["id"]
                    if pokemon_id in processed:
                        continue
                    processed.add(pokemon_id)

                    stats_dict = {
                        stat["stat"]["name"]: stat["base_stat"]
                        for stat in poke_data["stats"]
                    }

                    types = [t["type"]["name"] for t in poke_data["types"]]
                    primary_type = types[0] if types else None
                    secondary_type = types[1] if len(types) > 1 else None

                    generation_num = _determine_generation(pokemon_id)

                    if generation_num not in generations:
                        continue

                    is_legendary = False
                    if fetch_legendary:
                        is_legendary = _fetch_species_legendary(pokemon_id)
                        time.sleep(0.02)

                    pokemon_list.append({
                        "id": pokemon_id,
                        "name": poke_data["name"],
                        "generation": generation_num,
                        "primary_type": primary_type,
                        "secondary_type": secondary_type,
                        "is_legendary": is_legendary,
                        "form_name": poke_data.get("name", ""),
                        "hp": stats_dict.get("hp"),
                        "attack": stats_dict.get("attack"),
                        "defense": stats_dict.get("defense"),
                        "sp_atk": stats_dict.get("special-attack"),
                        "sp_def": stats_dict.get("special-defense"),
                        "speed": stats_dict.get("speed"),
                    })

                except Exception:
                    continue

                time.sleep(0.05)

            if not data.get("next"):
                break
            offset += limit

    except Exception as e:
        print(f"Error in bulk fetch: {e}")

    df = pd.DataFrame(pokemon_list)

    if len(df) > 0:
        stat_cols = ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]
        df["stat_total"] = df[stat_cols].sum(axis=1)

    if output_path:
        df.to_csv(output_path, index=False)
        print(f"\nSaved to {output_path}")

    print(f"\nTotal Pokemon: {len(df)}")
    return df


def load_pokemon_csv(path: str) -> pd.DataFrame:
    """Load Pokémon data from CSV."""
    df = pd.read_csv(path)
    
    # Ensure stat columns are numeric
    stat_cols = ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]
    for col in stat_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    
    # Compute stat_total if missing
    if "stat_total" not in df.columns:
        df["stat_total"] = df[stat_cols].sum(axis=1)
    
    return df


def aggregate_to_base_form(df: pd.DataFrame) -> pd.DataFrame:
    """
    Collapse alternate forms to base forms by taking the first occurrence per species.
    
    Args:
        df: DataFrame with Pokémon data.
    
    Returns:
        Deduplicated DataFrame (one row per species, base form preferred).
    """
    # Group by (id, name) and take the first row (usually base form)
    return df.groupby("name").first().reset_index()


def check_data_quality(df: pd.DataFrame) -> None:
    """Print data quality report."""
    print("\n=== Data Quality Report ===")
    print(f"Total rows: {len(df)}")
    print(f"Generations: {sorted(df['generation'].unique())}")
    print(f"Primary types: {df['primary_type'].nunique()}")
    print(f"Legendary Pokémon: {df['is_legendary'].sum()}")
    
    stat_cols = ["hp", "attack", "defense", "sp_atk", "sp_def", "speed"]
    print(f"\nMissing values:")
    for col in stat_cols:
        missing = df[col].isna().sum()
        if missing > 0:
            print(f"  {col}: {missing}")
    
    print(f"\nStat ranges (after removing NaN):")
    for col in stat_cols:
        valid = df[col].dropna()
        if len(valid) > 0:
            print(f"  {col}: [{valid.min()}, {valid.max()}]")
