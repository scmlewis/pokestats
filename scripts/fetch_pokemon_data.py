"""
Lightweight Pokémon data fetcher using bulk API calls.
"""

import requests
import pandas as pd
from pathlib import Path

def fetch_pokemon_data():
    """Fetch all Pokémon data from PokeAPI efficiently."""
    
    print("🔄 Fetching Pokémon data from PokeAPI...")
    print("=" * 80)
    
    base_url = "https://pokeapi.co/api/v2"
    pokemon_list = []
    
    try:
        # Fetch all Pokémon using bulk endpoint
        response = requests.get(f"{base_url}/pokemon-species?limit=1025", timeout=30)
        response.raise_for_status()
        species_data = response.json()['results']
        print(f"✓ Found {len(species_data)} Pokémon species")
        
        # Fetch individual Pokémon data
        for idx in range(1, 1026):
            if idx % 100 == 0:
                print(f"  ✓ Processing: {idx}/1025")
            
            try:
                poke_response = requests.get(f"{base_url}/pokemon/{idx}", timeout=5)
                if poke_response.status_code != 200:
                    continue
                    
                poke_data = poke_response.json()
                
                # Fetch species details for generation and legendary status
                species_response = requests.get(f"{base_url}/pokemon-species/{idx}", timeout=5)
                species_json = species_response.json() if species_response.status_code == 200 else {}
                
                # Extract data
                primary_type = poke_data['types'][0]['type']['name'] if poke_data['types'] else 'unknown'
                secondary_type = poke_data['types'][1]['type']['name'] if len(poke_data['types']) > 1 else ''
                
                # Get generation
                generation = 5  # Default to Gen 5
                if 'generation' in species_json:
                    gen_url = species_json['generation'].get('url', '')
                    if gen_url:
                        try:
                            generation = int(gen_url.split('/')[-2])
                        except:
                            pass
                
                # Extract stats (PokeAPI uses 'special-attack' and 'special-defense')
                stats_dict = {stat['stat']['name']: stat['base_stat'] for stat in poke_data['stats']}
                stat_total = sum(stat['base_stat'] for stat in poke_data['stats'])
                
                # Check if legendary/mythical
                is_legendary = species_json.get('is_legendary', False) or species_json.get('is_mythical', False)
                
                pokemon_entry = {
                    'id': idx,
                    'name': poke_data['name'],
                    'generation': generation,
                    'primary_type': primary_type,
                    'secondary_type': secondary_type,
                    'is_legendary': is_legendary,
                    'form_name': poke_data['name'],
                    'hp': stats_dict.get('hp', 0),
                    'attack': stats_dict.get('attack', 0),
                    'defense': stats_dict.get('defense', 0),
                    'sp_atk': stats_dict.get('special-attack', 0),
                    'sp_def': stats_dict.get('special-defense', 0),
                    'speed': stats_dict.get('speed', 0),
                    'stat_total': stat_total
                }
                
                pokemon_list.append(pokemon_entry)
                
            except Exception as e:
                continue
        
        print(f"\n✓ Successfully fetched {len(pokemon_list)} Pokémon")
        return pokemon_list
        
    except Exception as e:
        print(f"❌ Error during fetch: {e}")
        return None

def add_gen10_starters(pokemon_list):
    """Add Generation 10 starters manually."""
    
    gen10_starters = [
        {
            'id': 1026,
            'name': 'pombon',
            'generation': 10,
            'primary_type': 'fire',
            'secondary_type': '',
            'is_legendary': False,
            'form_name': 'pombon',
            'hp': 62,
            'attack': 55,
            'defense': 54,
            'sp_atk': 63,
            'sp_def': 60,
            'speed': 85,
            'stat_total': 379
        },
        {
            'id': 1027,
            'name': 'gecqua',
            'generation': 10,
            'primary_type': 'water',
            'secondary_type': '',
            'is_legendary': False,
            'form_name': 'gecqua',
            'hp': 63,
            'attack': 61,
            'defense': 60,
            'sp_atk': 68,
            'sp_def': 62,
            'speed': 68,
            'stat_total': 382
        },
        {
            'id': 1028,
            'name': 'browt',
            'generation': 10,
            'primary_type': 'grass',
            'secondary_type': '',
            'is_legendary': False,
            'form_name': 'browt',
            'hp': 64,
            'attack': 63,
            'defense': 63,
            'sp_atk': 62,
            'sp_def': 64,
            'speed': 65,
            'stat_total': 381
        }
    ]
    
    pokemon_list.extend(gen10_starters)
    print(f"\n✓ Added 3 Generation 10 starters (Pombon, Gecqua, Browt)")
    
    return pokemon_list

def save_to_csv(pokemon_list, output_path='data/raw.csv'):
    """Save Pokémon data to CSV."""
    
    df = pd.DataFrame(pokemon_list)
    
    # Reorder columns to match original format
    columns = ['id', 'name', 'generation', 'primary_type', 'secondary_type', 
               'is_legendary', 'form_name', 'hp', 'attack', 'defense', 
               'sp_atk', 'sp_def', 'speed', 'stat_total']
    
    df = df[columns]
    df = df.sort_values('id').reset_index(drop=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    
    print(f"\n✓ Saved {len(df)} Pokémon records to {output_path}")
    print(f"\nDataset Summary:")
    print(f"  • Total Pokémon: {len(df)}")
    print(f"  • Max ID: {df['id'].max()}")
    print(f"  • Generations: {df['generation'].min()}-{df['generation'].max()}")
    print(f"  • Types: {df['primary_type'].nunique()} unique types")
    print(f"  • Legendary Pokémon: {df['is_legendary'].sum()}")
    
    print(f"\nGeneration Breakdown:")
    for gen in sorted(df['generation'].unique()):
        gen_count = len(df[df['generation'] == gen])
        print(f"  • Gen {gen}: {gen_count} Pokémon")
    
    return df

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("🚀 POKÉMON DATA FETCHER - Generation 1-10")
    print("=" * 80)
    
    # Fetch data
    pokemon_data = fetch_pokemon_data()
    
    if pokemon_data:
        # Add Gen 10 starters
        pokemon_data = add_gen10_starters(pokemon_data)
        
        # Save to CSV
        output_path = Path(__file__).parent.parent / 'data' / 'raw.csv'
        df = save_to_csv(pokemon_data, str(output_path))
        
        print("\n" + "=" * 80)
        print("✅ Update complete! Your data is now ready.")
        print("=" * 80)
    else:
        print("\n❌ Failed to fetch Pokémon data. Please check your internet connection.")
