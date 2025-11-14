import requests
import json
import pandas as pd # Import pandas for data table creation

# --- Configuration ---
BASE_URL = "http://rest.nbaapi.com/api/PlayerDataAdvanced/query"

# Define the parameters for the query
params = {
    "season": 2025,
    "sortBy": "PER",     # Sort by Player Efficiency Rating
    "ascending": False,  # Top 10 players (highest PER)
    "pageNumber": 1,
    "pageSize": 1000      # Get the top 1000
}

def fetch_nba_stats(url, parameters):
    """
    Makes a GET request to the NBA Stats API and returns the JSON data.
    """
    try:
        print(f"Fetching Advanced Stats from: {url}...")
        print(f"Parameters: {parameters}")
        response = requests.get(url, params=parameters, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Handle different response structures
        if isinstance(data, dict):
            # If response is a dict, check for common data keys
            if 'data' in data:
                return data['data']
            elif 'results' in data:
                return data['results']
            elif 'players' in data:
                return data['players']
            else:
                # Return the whole dict if it's the data itself
                return data
        elif isinstance(data, list):
            return data
        else:
            print(f"Unexpected response format: {type(data)}")
            return data

    except requests.exceptions.Timeout:
        print("Error: Request timed out. The API may be slow or unavailable.")
    except requests.exceptions.RequestException as err:
        print(f"Error fetching data: {err}")
        if hasattr(err, 'response') and err.response is not None:
            print(f"Response status code: {err.response.status_code}")
            print(f"Response content: {err.response.text[:500]}")
    except json.JSONDecodeError as err:
        print(f"Error parsing JSON response: {err}")
    return None

def display_stats_table(stats_data):
    """
    Converts the JSON data into a pandas DataFrame and prints a clean table.
    """
    if not stats_data:
        print("No data received to display.")
        return

    # Handle case where stats_data is a single dict instead of a list
    if isinstance(stats_data, dict):
        stats_data = [stats_data]

    # 1. Convert the list of dictionaries (JSON data) into a DataFrame
    try:
        df = pd.DataFrame(stats_data)
    except Exception as e:
        print(f"Error creating DataFrame: {e}")
        print(f"Data type: {type(stats_data)}")
        print(f"Data sample: {stats_data[:2] if isinstance(stats_data, list) else stats_data}")
        return

    if df.empty:
        print("DataFrame is empty. No data to display.")
        return

    # Show available columns for debugging
    print(f"\nAvailable columns: {list(df.columns)}")
    
    # 2. Select and reorder the most relevant advanced stat columns for the table
    # Note: Column names must exactly match the JSON keys from the API.
    # Try different possible column name variations
    possible_columns = {
        'playerName': ['playerName', 'player_name', 'name', 'Player', 'PLAYER_NAME'],
        'team': ['team', 'Team', 'TEAM', 'teamAbbreviation', 'team_abbreviation'],
        'position': ['position', 'Position', 'POS', 'pos'],
        'age': ['age', 'Age', 'AGE'],
        'games': ['games', 'Games', 'GAMES', 'GP', 'gamesPlayed'],
        'per': ['per', 'PER', 'playerEfficiencyRating'],
        'tsPercent': ['tsPercent', 'ts_percent', 'TS%', 'trueShootingPercentage'],
        'usagePercent': ['usagePercent', 'usage_percent', 'USG%', 'usagePercentage'],
        'winShares': ['winShares', 'win_shares', 'WS', 'WinShares'],
        'box': ['box', 'Box', 'BOX', 'bpm', 'boxPlusMinus', 'BPM']
    }
    
    # Map to actual column names
    key_columns = []
    column_mapping = {}
    
    for desired_col, possible_names in possible_columns.items():
        found = False
        for possible_name in possible_names:
            if possible_name in df.columns:
                key_columns.append(possible_name)
                column_mapping[possible_name] = desired_col
                found = True
                break
        if not found:
            print(f"Warning: Could not find column matching {desired_col}")

    # 3. Create the final table, handling cases where a column might be missing
    if not key_columns:
        print("Error: No matching columns found. Displaying all available data:")
        print(df.head(10).to_string())
        return
    
    try:
        table = df[key_columns].head(10)  # Show top 10
        
        # Rename columns to standard names for display
        table = table.rename(columns=column_mapping)

        # 4. Print the resulting table to the terminal
        print("\n--- Top 10 Players by PER (Advanced Stats) ---")
        print(table.to_markdown(index=False, floatfmt=".2f")) # .2f formats floats to two decimal places

    except Exception as e:
        print(f"Error creating table: {e}")
        print("Displaying raw data:")
        print(df.head(10).to_string())


if __name__ == "__main__":
    stats_data = fetch_nba_stats(BASE_URL, params)

    if stats_data:
        display_stats_table(stats_data)

    print("\nScript finished.")

