import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import requests
import json
from datetime import datetime, timedelta

# Set page config
st.set_page_config(
    page_title="Basketball Analytics Dashboard",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Generate dummy basketball data
@st.cache_data
def generate_player_data():
    """Generate dummy player statistics"""
    np.random.seed(42)
    players = [
        "LeBron James", "Stephen Curry", "Kevin Durant", "Giannis Antetokounmpo",
        "Luka Doncic", "Jayson Tatum", "Joel Embiid", "Nikola Jokic",
        "Devin Booker", "Damian Lillard", "Kawhi Leonard", "Paul George",
        "Anthony Davis", "Jimmy Butler", "Trae Young", "Ja Morant",
        "Zion Williamson", "Jaylen Brown", "Pascal Siakam", "DeMar DeRozan"
    ]
    
    teams = ["Lakers", "Warriors", "Suns", "Celtics", "Nuggets", "Heat", 
             "Bucks", "Mavericks", "76ers", "Clippers"]
    
    positions = ["PG", "SG", "SF", "PF", "C"]
    
    data = []
    for player in players:
        team = np.random.choice(teams)
        position = np.random.choice(positions)
        games = np.random.randint(60, 82)
        points = np.random.normal(25, 5)
        rebounds = np.random.normal(7, 2)
        assists = np.random.normal(6, 2)
        steals = np.random.normal(1.5, 0.5)
        blocks = np.random.normal(1.0, 0.5)
        fg_pct = np.random.normal(0.47, 0.05)
        three_pct = np.random.normal(0.36, 0.06)
        ft_pct = np.random.normal(0.85, 0.05)
        
        data.append({
            "Player": player,
            "Team": team,
            "Position": position,
            "Games": games,
            "PPG": round(points, 1),
            "RPG": round(rebounds, 1),
            "APG": round(assists, 1),
            "SPG": round(steals, 1),
            "BPG": round(blocks, 1),
            "FG%": round(fg_pct, 3),
            "3P%": round(three_pct, 3),
            "FT%": round(ft_pct, 3),
            "Total Points": int(points * games),
            "Efficiency": round((points + rebounds + assists) / 3, 1)
        })
    
    return pd.DataFrame(data)

@st.cache_data
def generate_team_data():
    """Generate dummy team statistics"""
    np.random.seed(123)
    teams = ["Lakers", "Warriors", "Suns", "Celtics", "Nuggets", "Heat", 
             "Bucks", "Mavericks", "76ers", "Clippers", "Grizzlies", "Cavaliers",
             "Knicks", "Nets", "Hawks", "Bulls", "Raptors", "Pistons", "Magic", "Hornets"]
    
    data = []
    for team in teams:
        wins = np.random.randint(30, 65)
        losses = 82 - wins
        win_pct = wins / 82
        ppg = np.random.normal(115, 5)
        opp_ppg = np.random.normal(110, 5)
        fg_pct = np.random.normal(0.47, 0.03)
        three_pct = np.random.normal(0.36, 0.04)
        rebounds = np.random.normal(45, 3)
        assists = np.random.normal(26, 3)
        
        data.append({
            "Team": team,
            "Wins": wins,
            "Losses": losses,
            "Win %": round(win_pct, 3),
            "PPG": round(ppg, 1),
            "Opp PPG": round(opp_ppg, 1),
            "FG%": round(fg_pct, 3),
            "3P%": round(three_pct, 3),
            "RPG": round(rebounds, 1),
            "APG": round(assists, 1),
            "Point Diff": round(ppg - opp_ppg, 1)
        })
    
    df = pd.DataFrame(data)
    df = df.sort_values("Wins", ascending=False)
    return df

@st.cache_data
def generate_game_data():
    """Generate dummy game results"""
    np.random.seed(456)
    teams = ["Lakers", "Warriors", "Suns", "Celtics", "Nuggets", "Heat", 
             "Bucks", "Mavericks", "76ers", "Clippers"]
    
    games = []
    start_date = datetime(2024, 10, 15)
    
    for i in range(100):
        home_team = np.random.choice(teams)
        away_team = np.random.choice([t for t in teams if t != home_team])
        game_date = start_date + timedelta(days=i)
        
        home_score = np.random.randint(95, 135)
        away_score = np.random.randint(95, 135)
        
        games.append({
            "Date": game_date.strftime("%Y-%m-%d"),
            "Home Team": home_team,
            "Away Team": away_team,
            "Home Score": home_score,
            "Away Score": away_score,
            "Winner": home_team if home_score > away_score else away_team,
            "Total Points": home_score + away_score
        })
    
    return pd.DataFrame(games)

# Load data
player_df = generate_player_data()
team_df = generate_team_data()
game_df = generate_game_data()

# Main title
st.title("🏀 Basketball Analytics Dashboard")
st.markdown("---")

# Sidebar filters
st.sidebar.header("Filters")

# Player filters
selected_teams = st.sidebar.multiselect(
    "Select Teams",
    options=sorted(player_df["Team"].unique()),
    default=sorted(player_df["Team"].unique())
)

selected_positions = st.sidebar.multiselect(
    "Select Positions",
    options=sorted(player_df["Position"].unique()),
    default=sorted(player_df["Position"].unique())
)

min_ppg = st.sidebar.slider(
    "Minimum PPG",
    min_value=float(player_df["PPG"].min()),
    max_value=float(player_df["PPG"].max()),
    value=0.0,
    step=0.5
)

# Filter player data
filtered_players = player_df[
    (player_df["Team"].isin(selected_teams)) &
    (player_df["Position"].isin(selected_positions)) &
    (player_df["PPG"] >= min_ppg)
]

# NBA API functions
def fetch_nba_stats(url, parameters):
    """
    Makes a GET request to the NBA Stats API and returns the JSON data.
    """
    try:
        response = requests.get(url, params=parameters, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Handle different response structures
        if isinstance(data, dict):
            if 'data' in data:
                return data['data']
            elif 'results' in data:
                return data['results']
            elif 'players' in data:
                return data['players']
            else:
                return data
        elif isinstance(data, list):
            return data
        else:
            return data

    except requests.exceptions.Timeout:
        st.error("Error: Request timed out. The API may be slow or unavailable.")
        return None
    except requests.exceptions.RequestException as err:
        st.error(f"Error fetching data: {err}")
        if hasattr(err, 'response') and err.response is not None:
            st.error(f"Response status code: {err.response.status_code}")
        return None
    except json.JSONDecodeError as err:
        st.error(f"Error parsing JSON response: {err}")
        return None

def process_nba_data(stats_data):
    """
    Converts NBA API data into a clean DataFrame for display.
    """
    if not stats_data:
        return None

    # Handle case where stats_data is a single dict instead of a list
    if isinstance(stats_data, dict):
        stats_data = [stats_data]

    try:
        df = pd.DataFrame(stats_data)
    except Exception as e:
        st.error(f"Error creating DataFrame: {e}")
        return None

    if df.empty:
        st.warning("No data received from API.")
        return None

    # Map column names to display-friendly names
    column_mapping = {
        'playerName': 'Player',
        'team': 'Team',
        'position': 'Position',
        'age': 'Age',
        'games': 'Games',
        'per': 'PER',
        'tsPercent': 'TS%',
        'usagePercent': 'USG%',
        'winShares': 'Win Shares',
        'box': 'BPM',
        'minutesPlayed': 'Minutes'
    }
    
    # Select and rename columns that exist
    display_columns = []
    for api_col, display_name in column_mapping.items():
        if api_col in df.columns:
            display_columns.append(api_col)
    
    if not display_columns:
        # If no mapped columns found, show all columns
        return df
    
    result_df = df[display_columns].copy()
    result_df = result_df.rename(columns={api_col: display_name for api_col, display_name in column_mapping.items() if api_col in display_columns})
    
    return result_df

# Load cluster data
@st.cache_data
def load_player_clusters():
    """Load player data with clusters"""
    try:
        df = pd.read_csv("df_combined_with_clusters.csv")
        return df
    except FileNotFoundError:
        st.error("File 'df_combined_with_clusters.csv' not found. Please ensure the file is in the same directory.")
        return None
    except Exception as e:
        st.error(f"Error loading player clusters: {e}")
        return None

@st.cache_data
def load_lineup_clusters():
    """Load lineup data with clusters"""
    try:
        df = pd.read_csv("df_lineups_with_clusters.csv")
        return df
    except FileNotFoundError:
        st.error("File 'df_lineups_with_clusters.csv' not found. Please ensure the file is in the same directory.")
        return None
    except Exception as e:
        st.error(f"Error loading lineup clusters: {e}")
        return None

# Player cluster descriptions
PLAYER_CLUSTER_DESCRIPTIONS = {
    0: {
        "name": "Low Volume, High Assist/Steal Rookies/Bench Players",
        "description": "Very low games (2), minutes played (4), and offensive stats (offensiveWS, DPM, O-DPM) but relatively high assist (AST/100, AST%) and steal (STL/100, STL%) percentages for their limited playtime. Very low usage. High defensive box plus/minus (defensiveBox). Likely a raw, young player with defensive potential and playmaking ability, but very limited offensive role. High positive DPM Improvement suggests potential growth."
    },
    1: {
        "name": "Elite Veteran All-Around Forwards",
        "description": "High games (67) and minutes (2289), elite DPM (6.66), PER (30.5), Win Shares (11.5), and Box Plus/Minus (9.5). Excellent offensive (O-DPM 4.37, offensiveBox 6.9) and defensive (D-DPM 2.29, defensiveBox 2.5) contributions. High REB/100 (18.55) and significant FTA/100 (13.7). Low three-point attempt rate (threePAR, FG3ARate%). This cluster likely represents dominant, established veteran bigs/forwards who contribute heavily across all facets of the game, especially inside the arc and rebounding."
    },
    2: {
        "name": "Hyper-Efficient, Low Volume Specialists",
        "description": "Extremely low games (1) and minutes (2), but exceptionally high PER (53.6), tsPercent (1.0), and offensive rebound percentage (offensiveRBPercent 54.8). High Box Plus/Minus (19.6) but negative defensiveBox. Also, high BLK/100 (1.681). This suggests players with very limited playing time who were hyper-efficient on offense, possibly in specific roles like rim protection or offensive rebounding, but not necessarily well-rounded."
    },
    3: {
        "name": "Low-Impact Shooters",
        "description": "Low games (6), minutes (17), and overall impact stats (DPM -2.26, Box -2.54, winShares 0.1). Below average PER (29.8) and usage (35.2). Higher FG3A/100 (10.214) and FG3% (0.338) compared to some other lower-tier clusters, indicating a tendency to shoot from distance, but with limited efficiency. Moderate total rebound percentage. Likely bench players or rookies with a primary role as a three-point threat."
    },
    4: {
        "name": "Elite All-NBA Center",
        "description": "High games (70) and minutes (2571), elite PER (32.0), DPM (6.64), Win Shares (16.4), and VORP (9.8). Exceptional playmaking (AST/100 10.641, AST% 0.336) for a big. High overall rebounding (totalRBPercent 19.1, REB/100 16.789). Strong offensive (O-DPM 4.99, offensiveBox 9.9) and defensive (D-DPM 1.65, defensiveBox 3.3) box scores. Efficient scoring with good TS% (0.663) and FTA/100 (8.899). This archetype clearly represents a top-tier, MVP-caliber center known for all-around dominance."
    },
    5: {
        "name": "Promising Young Wing/Forward",
        "description": "Very low games (2) and minutes (6), but high PER (45.4) and TS% (1.5). Notably high defensive rebound percentage (defensiveRBPercent 55.8) and defensive box plus/minus (defensiveBox 10.8), leading to a very high overall box (30.7). High three-point attempt rate (threePAR 1.0) and high FG3% (0.336). Suggests a young wing or forward with significant two-way potential, particularly on defense and as a shooter, though with extremely limited sample size."
    },
    6: {
        "name": "Elite Scoring Guards/Wings",
        "description": "High games (76) and minutes (2598), elite PER (30.7), DPM (6.2), Win Shares (16.7), and VORP (8.9). High usage (34.8%) and assist percentage (31.3%). Strong steal (STL% 0.022) and block (BLK% 0.013) rates for a guard. High FTA/100 (13.579) and strong TS% (0.637) despite a moderate FG3%. This archetype represents an elite, high-volume scoring guard or wing who also contributes significantly in playmaking and defense."
    },
    7: {
        "name": "Dominant Interior Scoring Bigs",
        "description": "Moderate games (30) and minutes (857). Good PER (27.3) and DPM (1.65). Very high usage (34.7%). Extremely high FTA/100 (13.914) and high RimFGA/100 (11.983) with good RimFG% (0.685), indicating a player who attacks the basket aggressively and draws fouls. Strong overall rebounding (totalRBPercent 13.6, REB/100 11.502) and assist numbers for a big (AST% 0.324). This archetype is a dominant, high-usage interior scorer and rebounder, potentially prone to turnovers."
    }
}

# Lineup cluster descriptions
LINEUP_CLUSTER_DESCRIPTIONS = {
    0: {
        "name": "Ball Movers and Smart Players",
        "description": "This archetype is characterized by excellent ball movement and efficient scoring, exhibiting the highest AST/TO (2.47), high eFG% (58.2%), high TS% (61.1%), and a positive NetRtg (1.1)."
    },
    1: {
        "name": "Three Point Focus",
        "description": "This archetype generally showed lower efficiency across many positive metrics (e.g., OffRtg: 103.8, NetRtg: -5.6, eFG%: 49.5, TS%: 52.9, PACE: 100.7) compared to others. While its name suggests three-point emphasis, the cluster's overall efficiency was comparatively low."
    },
    2: {
        "name": "Up-Tempo Runners",
        "description": "This archetype is defined by a high-paced offensive style, reflected in the highest PACE (102.12) and strong offensive rebounding (OREB%: 30.66), alongside a solid OffRtg (112.68)."
    },
    3: {
        "name": "Defensive Juggernauts",
        "description": "This highly efficient archetype excels across the board, boasting the highest NetRtg (15.04), highest OffRtg (120.16), lowest DefRtg (105.12), and highest eFG% (58.89) and TS% (61.73). Its significantly low Defensive Rating is a key defining characteristic."
    }
}

# Main dashboard
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["📊 Player Stats", "🏆 Team Stats", "🎮 Game Results", "📈 Analytics", "🌐 NBA API", "👥 Player Clusters", "🏀 Lineups"])

with tab1:
    st.header("Player Statistics")
    
    # Player Search Section
    st.subheader("🔍 Search Player")
    player_cluster_df = load_player_clusters()
    lineup_cluster_df = load_lineup_clusters()
    
    if player_cluster_df is not None and not player_cluster_df.empty:
        # Get unique player names for search
        player_names = sorted(player_cluster_df['playerName'].unique().tolist())
        
        # Search box
        selected_player = st.selectbox(
            "Search for a player",
            options=[""] + player_names,
            format_func=lambda x: "Select a player..." if x == "" else x,
            index=0
        )
        
        if selected_player and selected_player != "":
            # Find player in cluster data
            player_data = player_cluster_df[player_cluster_df['playerName'].str.lower() == selected_player.lower()]
            
            if not player_data.empty:
                player_row = player_data.iloc[0]
                player_cluster = int(player_row['cluster']) if pd.notna(player_row['cluster']) else None
                
                # Display player info
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Player", selected_player)
                with col2:
                    st.metric("Position", player_row.get('position', 'N/A'))
                with col3:
                    st.metric("Team", player_row.get('Team', 'N/A'))
                
                # 1. Show player cluster description
                if player_cluster is not None and player_cluster in PLAYER_CLUSTER_DESCRIPTIONS:
                    st.subheader("Playstyle Description")
                    cluster_info = PLAYER_CLUSTER_DESCRIPTIONS[player_cluster]
                    st.info(f"**Cluster {player_cluster}: {cluster_info['name']}**\n\n{cluster_info['description']}")
                
                # 2. Find best lineup based on NetRtg
                if lineup_cluster_df is not None and not lineup_cluster_df.empty:
                    st.subheader("Best Lineup (by Net Rating)")
                    
                    # Find lineups containing this player
                    # Check both normalized and original player names
                    player_lineups = lineup_cluster_df[
                        (lineup_cluster_df['original_player_names'].str.contains(selected_player, case=False, na=False)) |
                        (lineup_cluster_df['normalized_lineup_players'].str.contains(selected_player.lower(), case=False, na=False))
                    ].copy()
                    
                    if not player_lineups.empty:
                        # Sort by NetRtg descending
                        best_lineup = player_lineups.nlargest(1, 'NetRtg').iloc[0]
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Lineup:** {best_lineup['Lineups']}")
                            st.write(f"**Team:** {best_lineup['TEAM']}")
                            st.write(f"**Games Played:** {best_lineup['GP']}")
                        with col2:
                            st.metric("Net Rating", f"{best_lineup['NetRtg']:.2f}")
                            st.metric("Offensive Rating", f"{best_lineup['OffRtg']:.2f}")
                            st.metric("Defensive Rating", f"{best_lineup['DefRtg']:.2f}")
                    else:
                        st.info("No lineup data found for this player.")
                
                # 3. Performance Radar Chart
                st.subheader("Performance Radar Chart")
                
                # Get averages for comparison
                # For OffRtg, DefRtg, PIE - we need to get from lineups
                # For PER, TS% - we can get from player data
                # For PPG - we might need to calculate from player data
                
                # Get player's lineup stats (average across all their lineups)
                if lineup_cluster_df is not None and not lineup_cluster_df.empty:
                    player_lineups_stats = lineup_cluster_df[
                        (lineup_cluster_df['original_player_names'].str.contains(selected_player, case=False, na=False)) |
                        (lineup_cluster_df['normalized_lineup_players'].str.contains(selected_player.lower(), case=False, na=False))
                    ]
                    
                    if not player_lineups_stats.empty:
                        avg_offrtg = player_lineups_stats['OffRtg'].mean()
                        avg_defrtg = player_lineups_stats['DefRtg'].mean()
                        avg_pie = player_lineups_stats['PIE'].mean()
                    else:
                        # Use overall averages if no lineup data
                        avg_offrtg = lineup_cluster_df['OffRtg'].mean() if not lineup_cluster_df.empty else 110
                        avg_defrtg = lineup_cluster_df['DefRtg'].mean() if not lineup_cluster_df.empty else 110
                        avg_pie = lineup_cluster_df['PIE'].mean() if not lineup_cluster_df.empty else 50
                else:
                    avg_offrtg = 110
                    avg_defrtg = 110
                    avg_pie = 50
                
                # Get player stats
                player_per = player_row.get('per', 0) if pd.notna(player_row.get('per')) else 0
                player_ts = player_row.get('tsPercent', 0) if pd.notna(player_row.get('tsPercent')) else 0
                
                # Calculate PPG from player data (points = per * games / games, but we need actual points)
                # Try to get from FGA/100 and FG% if available, or use a proxy
                if 'FGA/100' in player_row and 'FG2%' in player_row:
                    # Rough estimate: FGA/100 * FG% * 2 + 3PA * 3P% * 3
                    fga_per_100 = player_row.get('FGA/100', 0) if pd.notna(player_row.get('FGA/100')) else 0
                    fg2_pct = player_row.get('FG2%', 0) if pd.notna(player_row.get('FG2%')) else 0
                    fg3a_per_100 = player_row.get('FG3A/100', 0) if pd.notna(player_row.get('FG3A/100')) else 0
                    fg3_pct = player_row.get('FG3%', 0) if pd.notna(player_row.get('FG3%')) else 0
                    player_ppg = (fga_per_100 * fg2_pct * 2 + fg3a_per_100 * fg3_pct * 3) / 100
                else:
                    # Use a proxy based on PER and usage
                    player_ppg = player_per * 0.8  # Rough approximation
                
                # Get averages for comparison
                all_players_avg_per = player_cluster_df['per'].mean() if 'per' in player_cluster_df.columns else 20
                all_players_avg_ts = player_cluster_df['tsPercent'].mean() if 'tsPercent' in player_cluster_df.columns else 0.55
                all_lineups_avg_offrtg = lineup_cluster_df['OffRtg'].mean() if lineup_cluster_df is not None and not lineup_cluster_df.empty else 110
                all_lineups_avg_defrtg = lineup_cluster_df['DefRtg'].mean() if lineup_cluster_df is not None and not lineup_cluster_df.empty else 110
                all_lineups_avg_pie = lineup_cluster_df['PIE'].mean() if lineup_cluster_df is not None and not lineup_cluster_df.empty else 50
                all_players_avg_ppg = player_ppg  # Use same calculation for average
                
                # Normalize values for radar chart (0-100 scale)
                # Player values
                player_values = [
                    (avg_offrtg / all_lineups_avg_offrtg) * 100 if all_lineups_avg_offrtg > 0 else 50,
                    (avg_defrtg / all_lineups_avg_defrtg) * 100 if all_lineups_avg_defrtg > 0 else 50,
                    (avg_pie / all_lineups_avg_pie) * 100 if all_lineups_avg_pie > 0 else 50,
                    (player_per / all_players_avg_per) * 100 if all_players_avg_per > 0 else 50,
                    (player_ppg / all_players_avg_ppg) * 100 if all_players_avg_ppg > 0 else 50,
                    (player_ts / all_players_avg_ts) * 100 if all_players_avg_ts > 0 else 50
                ]
                
                # Average values (baseline at 100)
                avg_values = [100, 100, 100, 100, 100, 100]
                
                # Create radar chart
                fig_radar = go.Figure()
                
                fig_radar.add_trace(go.Scatterpolar(
                    r=player_values,
                    theta=['OffRtg', 'DefRtg', 'PIE', 'PER', 'PPG', 'TS%'],
                    fill='toself',
                    name=selected_player,
                    line_color='blue'
                ))
                
                fig_radar.add_trace(go.Scatterpolar(
                    r=avg_values,
                    theta=['OffRtg', 'DefRtg', 'PIE', 'PER', 'PPG', 'TS%'],
                    fill='toself',
                    name='Average',
                    line_color='gray',
                    opacity=0.5
                ))
                
                fig_radar.update_layout(
                    polar=dict(
                        radialaxis=dict(visible=True, range=[0, 150])
                    ),
                    showlegend=True,
                    title=f"{selected_player} Performance vs Average"
                )
                
                st.plotly_chart(fig_radar, use_container_width=True)
                
                # 4. Scatter plot: OffRtg vs DefRtg with player highlighted
                if player_cluster is not None and lineup_cluster_df is not None and not lineup_cluster_df.empty:
                    st.subheader("Offensive vs Defensive Rating: Player vs Cluster")
                    
                    # Get all players in the same cluster
                    cluster_players = player_cluster_df[player_cluster_df['cluster'] == player_cluster]['playerName'].tolist()
                    
                    # Get lineups for all players in the cluster
                    cluster_lineups = lineup_cluster_df[
                        lineup_cluster_df['original_player_names'].str.contains('|'.join(cluster_players), case=False, na=False, regex=True)
                    ].copy()
                    
                    if not cluster_lineups.empty:
                        # Create scatter plot
                        fig_scatter = go.Figure()
                        
                        # Plot all cluster lineups
                        fig_scatter.add_trace(go.Scatter(
                            x=cluster_lineups['OffRtg'],
                            y=cluster_lineups['DefRtg'],
                            mode='markers',
                            name=f'Cluster {player_cluster} Lineups',
                            marker=dict(color='lightblue', size=8, opacity=0.6),
                            text=cluster_lineups['Lineups'],
                            hovertemplate='<b>%{text}</b><br>OffRtg: %{x}<br>DefRtg: %{y}<extra></extra>'
                        ))
                        
                        # Highlight player's lineups
                        player_lineups_for_scatter = cluster_lineups[
                            (cluster_lineups['original_player_names'].str.contains(selected_player, case=False, na=False)) |
                            (cluster_lineups['normalized_lineup_players'].str.contains(selected_player.lower(), case=False, na=False))
                        ]
                        
                        if not player_lineups_for_scatter.empty:
                            fig_scatter.add_trace(go.Scatter(
                                x=player_lineups_for_scatter['OffRtg'],
                                y=player_lineups_for_scatter['DefRtg'],
                                mode='markers',
                                name=f'{selected_player} Lineups',
                                marker=dict(color='red', size=12, symbol='star'),
                                text=player_lineups_for_scatter['Lineups'],
                                hovertemplate='<b>%{text}</b><br>OffRtg: %{x}<br>DefRtg: %{y}<extra></extra>'
                            ))
                        
                        fig_scatter.update_layout(
                            title=f"{selected_player} vs Cluster {player_cluster} Lineups",
                            xaxis_title="Offensive Rating",
                            yaxis_title="Defensive Rating",
                            showlegend=True
                        )
                        
                        st.plotly_chart(fig_scatter, use_container_width=True)
                    else:
                        st.info("No lineup data available for cluster comparison.")
                
                st.markdown("---")
            else:
                st.warning(f"Player '{selected_player}' not found in the database.")
    
    # Full player table
    st.subheader("Complete Player Statistics")
    st.dataframe(filtered_players, use_container_width=True, hide_index=True)

with tab2:
    st.header("Team Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Teams", len(team_df))
    with col2:
        st.metric("Best Record", f"{team_df.iloc[0]['Wins']}-{team_df.iloc[0]['Losses']}")
    with col3:
        st.metric("Avg PPG", f"{team_df['PPG'].mean():.1f}")
    with col4:
        st.metric("Avg Win %", f"{team_df['Win %'].mean():.3f}")
    
    # Standings
    st.subheader("League Standings")
    st.dataframe(team_df, use_container_width=True, hide_index=True)
    
    # Team visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Wins bar chart
        top_teams = team_df.head(10)
        fig_wins = px.bar(
            top_teams,
            x="Team",
            y="Wins",
            title="Top 10 Teams by Wins",
            color="Wins",
            color_continuous_scale="Blues"
        )
        fig_wins.update_xaxes(tickangle=45)
        st.plotly_chart(fig_wins, use_container_width=True)
    
    with col2:
        # PPG vs Opp PPG
        fig_off_def = px.scatter(
            team_df,
            x="PPG",
            y="Opp PPG",
            size="Wins",
            color="Win %",
            hover_data=["Team"],
            title="Offensive vs Defensive Rating",
            labels={"PPG": "Points Per Game", "Opp PPG": "Opponent Points Per Game"},
            color_continuous_scale="RdYlGn"
        )
        st.plotly_chart(fig_off_def, use_container_width=True)
    
    # Win percentage distribution
    fig_dist = px.histogram(
        team_df,
        x="Win %",
        nbins=20,
        title="Win Percentage Distribution",
        labels={"Win %": "Win Percentage", "count": "Number of Teams"}
    )
    st.plotly_chart(fig_dist, use_container_width=True)

with tab3:
    st.header("Game Results")
    
    # Recent games
    st.subheader("Recent Games")
    recent_games = game_df.tail(20)
    st.dataframe(recent_games, use_container_width=True, hide_index=True)
    
    # Game statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_total = game_df["Total Points"].mean()
        st.metric("Average Total Points", f"{avg_total:.1f}")
    
    with col2:
        highest_total = game_df["Total Points"].max()
        st.metric("Highest Scoring Game", f"{highest_total} points")
    
    with col3:
        total_games = len(game_df)
        st.metric("Total Games", total_games)
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Total points distribution
        fig_points = px.histogram(
            game_df,
            x="Total Points",
            nbins=20,
            title="Total Points Distribution",
            labels={"Total Points": "Total Points", "count": "Number of Games"}
        )
        st.plotly_chart(fig_points, use_container_width=True)
    
    with col2:
        # Team wins
        team_wins = pd.concat([
            game_df[game_df["Winner"] == game_df["Home Team"]]["Winner"],
            game_df[game_df["Winner"] == game_df["Away Team"]]["Winner"]
        ]).value_counts().reset_index()
        team_wins.columns = ["Team", "Wins"]
        team_wins = team_wins.sort_values("Wins", ascending=False).head(10)
        
        fig_wins = px.bar(
            team_wins,
            x="Team",
            y="Wins",
            title="Wins by Team (from Game Data)",
            color="Wins",
            color_continuous_scale="Greens"
        )
        fig_wins.update_xaxes(tickangle=45)
        st.plotly_chart(fig_wins, use_container_width=True)

with tab4:
    st.header("Advanced Analytics")
    
    # Player efficiency analysis
    st.subheader("Player Efficiency Analysis")
    
    # Create efficiency categories
    filtered_players["Efficiency Category"] = pd.cut(
        filtered_players["Efficiency"],
        bins=[0, 15, 20, 25, 100],
        labels=["Low", "Medium", "High", "Elite"]
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Efficiency distribution
        eff_counts = filtered_players["Efficiency Category"].value_counts()
        fig_pie = px.pie(
            values=eff_counts.values,
            names=eff_counts.index,
            title="Player Efficiency Distribution"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Triple-double potential (PPG, RPG, APG all > 10)
        filtered_players["Triple Double Potential"] = (
            (filtered_players["PPG"] >= 10) &
            (filtered_players["RPG"] >= 10) &
            (filtered_players["APG"] >= 10)
        )
        
        td_players = filtered_players[filtered_players["Triple Double Potential"]]
        st.write(f"**Players with Triple-Double Potential:** {len(td_players)}")
        if len(td_players) > 0:
            st.dataframe(
                td_players[["Player", "Team", "PPG", "RPG", "APG"]],
                use_container_width=True,
                hide_index=True
            )
    
    # Team comparison
    st.subheader("Team Performance Comparison")
    
    selected_teams_compare = st.multiselect(
        "Select teams to compare",
        options=sorted(team_df["Team"].unique()),
        default=sorted(team_df["Team"].unique())[:5]
    )
    
    if selected_teams_compare:
        compare_df = team_df[team_df["Team"].isin(selected_teams_compare)]
        
        fig_radar = go.Figure()
        
        for team in selected_teams_compare:
            team_data = team_df[team_df["Team"] == team].iloc[0]
            fig_radar.add_trace(go.Scatterpolar(
                r=[
                    team_data["Win %"] * 100,
                    team_data["PPG"],
                    team_data["FG%"] * 100,
                    team_data["3P%"] * 100,
                    team_data["RPG"],
                    team_data["APG"]
                ],
                theta=["Win %", "PPG", "FG%", "3P%", "RPG", "APG"],
                fill="toself",
                name=team
            ))
        
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True)
            ),
            showlegend=True,
            title="Team Performance Radar Chart"
        )
        
        st.plotly_chart(fig_radar, use_container_width=True)

with tab5:
    st.header("🌐 NBA API - Real-Time Player Statistics")
    st.markdown("Query the NBA API to get real-time advanced player statistics.")
    
    # API Configuration
    BASE_URL = "http://rest.nbaapi.com/api/PlayerDataAdvanced/query"
    
    col1, col2 = st.columns(2)
    
    with col1:
        season = st.number_input("Season", min_value=2020, max_value=2025, value=2025, step=1)
        page_size = st.number_input("Number of Players", min_value=10, max_value=1000, value=1000, step=10)
    
    with col2:
        sort_by = st.selectbox(
            "Sort By",
            options=["PER", "winShares", "box", "tsPercent", "usagePercent"],
            index=0
        )
        ascending = st.checkbox("Ascending Order", value=False)
    
    # Button to fetch data
    if st.button("🔍 Query NBA API", type="primary", use_container_width=True):
        with st.spinner("Fetching data from NBA API..."):
            params = {
                "season": int(season),
                "sortBy": sort_by,
                "ascending": ascending,
                "pageNumber": 1,
                "pageSize": int(page_size)
            }
            
            stats_data = fetch_nba_stats(BASE_URL, params)
            
            if stats_data:
                df = process_nba_data(stats_data)
                
                if df is not None and not df.empty:
                    st.success(f"✅ Successfully fetched {len(df)} players!")
                    
                    # Display summary metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Players", len(df))
                    with col2:
                        if 'PER' in df.columns:
                            st.metric("Avg PER", f"{df['PER'].mean():.2f}")
                    with col3:
                        if 'Games' in df.columns:
                            st.metric("Avg Games", f"{df['Games'].mean():.1f}")
                    with col4:
                        if 'Age' in df.columns:
                            st.metric("Avg Age", f"{df['Age'].mean():.1f}")
                    
                    # Display the table
                    st.subheader("Player Statistics Table")
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    
                    # Option to download as CSV
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download as CSV",
                        data=csv,
                        file_name=f"nba_stats_{season}_{sort_by}.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("No data to display.")
            else:
                st.error("Failed to fetch data from NBA API. Please try again.")
    
    # Instructions
    with st.expander("ℹ️ How to use"):
        st.markdown("""
        1. Select the **season** you want to query (2020-2025)
        2. Choose how many **players** to retrieve (10-1000)
        3. Select the **sorting** criteria (PER, Win Shares, BPM, etc.)
        4. Click the **"Query NBA API"** button to fetch data
        5. View the results in the table below
        6. Download the data as CSV if needed
        """)

with tab6:
    st.header("👥 Player Clusters Analysis")
    st.markdown("Analyze players organized by their performance clusters.")
    
    # Load player cluster data
    player_cluster_df = load_player_clusters()
    
    if player_cluster_df is not None and not player_cluster_df.empty:
        # Cluster dropdown selector
        available_clusters = sorted(player_cluster_df['cluster'].unique())
        
        # Create cluster options with names for the dropdown
        cluster_options = ["All Clusters"] + available_clusters
        cluster_display_map = {cluster: f"Cluster {cluster}: {PLAYER_CLUSTER_DESCRIPTIONS.get(cluster, {}).get('name', 'Unknown')}" 
                              for cluster in available_clusters}
        cluster_display_map["All Clusters"] = "All Clusters"
        
        # Dropdown for single cluster selection
        selected_cluster_display = st.selectbox(
            "Select Cluster to View",
            options=cluster_options,
            format_func=lambda x: cluster_display_map.get(x, f"Cluster {x}")
        )
        
        # Determine which clusters to show
        if selected_cluster_display == "All Clusters":
            selected_clusters = available_clusters
        else:
            selected_clusters = [selected_cluster_display]
        
        # Filter by selected clusters
        if selected_clusters:
            filtered_df = player_cluster_df[player_cluster_df['cluster'].isin(selected_clusters)].copy()
            
            # Display cluster description for selected cluster(s)
            if selected_cluster_display != "All Clusters":
                # Show description for the single selected cluster
                cluster_id = selected_cluster_display
                if cluster_id in PLAYER_CLUSTER_DESCRIPTIONS:
                    st.subheader(f"Cluster {cluster_id}: {PLAYER_CLUSTER_DESCRIPTIONS[cluster_id]['name']}")
                    st.info(PLAYER_CLUSTER_DESCRIPTIONS[cluster_id]['description'])
            else:
                # Show descriptions for all clusters if "All Clusters" is selected
                st.subheader("Cluster Descriptions")
                for cluster_id in selected_clusters:
                    if cluster_id in PLAYER_CLUSTER_DESCRIPTIONS:
                        with st.expander(f"Cluster {cluster_id}: {PLAYER_CLUSTER_DESCRIPTIONS[cluster_id]['name']}"):
                            st.write(PLAYER_CLUSTER_DESCRIPTIONS[cluster_id]['description'])
            
            # Player table with filters - moved to top
            st.subheader("Player Details")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                position_filter = st.multiselect(
                    "Filter by Position",
                    options=sorted(filtered_df['position'].unique()),
                    default=sorted(filtered_df['position'].unique())
                )
            with col2:
                team_filter = st.multiselect(
                    "Filter by Team",
                    options=sorted(filtered_df['Team'].unique()),
                    default=sorted(filtered_df['Team'].unique())
                )
            with col3:
                # Use 'per' column if available, otherwise try 'PER'
                per_col = 'per' if 'per' in filtered_df.columns else 'PER'
                if per_col in filtered_df.columns:
                    min_per = st.slider(
                        "Minimum PER",
                        min_value=float(filtered_df[per_col].min()),
                        max_value=float(filtered_df[per_col].max()),
                        value=0.0,
                        step=0.5
                    )
                else:
                    min_per = 0.0
                    st.info("PER column not available for filtering")
            
            # Apply filters
            per_col = 'per' if 'per' in filtered_df.columns else 'PER'
            if per_col in filtered_df.columns:
                display_df = filtered_df[
                    (filtered_df['position'].isin(position_filter)) &
                    (filtered_df['Team'].isin(team_filter)) &
                    (filtered_df[per_col] >= min_per)
                ]
            else:
                display_df = filtered_df[
                    (filtered_df['position'].isin(position_filter)) &
                    (filtered_df['Team'].isin(team_filter))
                ]
            
            # Select key columns for display - focus on the requested columns
            display_columns = ['playerName', 'position', 'per', 'tsPercent', 'winShares']
            available_display_cols = [col for col in display_columns if col in display_df.columns]
            
            # Rename columns for better display
            if available_display_cols:
                display_df_formatted = display_df[available_display_cols].copy()
                # Rename for better readability
                column_rename_map = {
                    'playerName': 'Player Name',
                    'position': 'Position',
                    'per': 'PER',
                    'tsPercent': 'TS%',
                    'winShares': 'Win Shares'
                }
                display_df_formatted = display_df_formatted.rename(columns=column_rename_map)
                st.dataframe(display_df_formatted, use_container_width=True, hide_index=True)
            else:
                st.warning("Requested columns not found in the data.")
            
            # Download option - only include requested columns
            if available_display_cols:
                csv = display_df_formatted.to_csv(index=False)
                st.download_button(
                    label="📥 Download Filtered Data as CSV",
                    data=csv,
                    file_name="player_clusters_filtered.csv",
                    mime="text/csv"
                )
            
            # Summary statistics by cluster - focus on requested columns
            st.subheader("Summary Statistics by Cluster")
            # Use playerName or Player column for count
            count_col = 'playerName' if 'playerName' in filtered_df.columns else ('Player' if 'Player' in filtered_df.columns else 'Team')
            cluster_summary = filtered_df.groupby('cluster').agg({
                count_col: 'count',
                'per': 'mean',
                'tsPercent': 'mean',
                'winShares': 'mean'
            }).round(2)
            cluster_summary.columns = ['Player Count', 'Avg PER', 'Avg TS%', 'Avg Win Shares']
            st.dataframe(cluster_summary, use_container_width=True)
            
            # Scatter plot: TS% vs PER by cluster (focusing on requested columns)
            per_col = 'per' if 'per' in filtered_df.columns else 'PER'
            ts_col = 'tsPercent' if 'tsPercent' in filtered_df.columns else 'tsPercent'
            hover_cols = ['playerName' if 'playerName' in filtered_df.columns else 'Player', 'Team', 'position']
            hover_cols = [col for col in hover_cols if col in filtered_df.columns]
            
            if per_col in filtered_df.columns and ts_col in filtered_df.columns:
                fig_scatter = px.scatter(
                    filtered_df,
                    x=per_col,
                    y=ts_col,
                    color='cluster',
                    hover_data=hover_cols,
                    title="PER vs TS% by Cluster",
                    labels={per_col: 'Player Efficiency Rating', ts_col: 'True Shooting %'}
                )
                st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            st.info("Please select at least one cluster to view.")
    else:
        st.warning("Player cluster data not available. Please ensure 'df_combined_with_clusters.csv' is in the directory.")

with tab7:
    st.header("🏀 Lineup Clusters Analysis")
    st.markdown("Analyze team lineups organized by their performance clusters.")
    
    # Load lineup cluster data
    lineup_cluster_df = load_lineup_clusters()
    
    if lineup_cluster_df is not None and not lineup_cluster_df.empty:
        # Cluster dropdown selector
        available_clusters = sorted(lineup_cluster_df['cluster'].unique())
        
        # Create cluster options with names for the dropdown
        cluster_options = ["All Clusters"] + available_clusters
        cluster_display_map = {cluster: f"Cluster {cluster}: {LINEUP_CLUSTER_DESCRIPTIONS.get(cluster, {}).get('name', 'Unknown')}" 
                              for cluster in available_clusters}
        cluster_display_map["All Clusters"] = "All Clusters"
        
        # Dropdown for single cluster selection
        selected_cluster_display = st.selectbox(
            "Select Cluster to View",
            options=cluster_options,
            format_func=lambda x: cluster_display_map.get(x, f"Cluster {x}")
        )
        
        # Determine which clusters to show
        if selected_cluster_display == "All Clusters":
            selected_clusters = available_clusters
        else:
            selected_clusters = [selected_cluster_display]
        
        # Display cluster description for selected cluster - directly under dropdown
        if selected_cluster_display != "All Clusters":
            # Show description for the single selected cluster
            cluster_id = selected_cluster_display
            if cluster_id in LINEUP_CLUSTER_DESCRIPTIONS:
                st.subheader(f"Cluster {cluster_id}: {LINEUP_CLUSTER_DESCRIPTIONS[cluster_id]['name']}")
                st.info(LINEUP_CLUSTER_DESCRIPTIONS[cluster_id]['description'])
        else:
            # Show descriptions for all clusters if "All Clusters" is selected
            st.subheader("Lineup Cluster Descriptions")
            for cluster_id in selected_clusters:
                if cluster_id in LINEUP_CLUSTER_DESCRIPTIONS:
                    st.subheader(f"Cluster {cluster_id}: {LINEUP_CLUSTER_DESCRIPTIONS[cluster_id]['name']}")
                    st.info(LINEUP_CLUSTER_DESCRIPTIONS[cluster_id]['description'])
        
        # Team filter
        available_teams = sorted(lineup_cluster_df['TEAM'].unique())
        selected_teams = st.multiselect(
            "Filter by Team",
            options=available_teams,
            default=available_teams
        )
        
        # Filter data
        if selected_clusters and selected_teams:
            filtered_lineups = lineup_cluster_df[
                (lineup_cluster_df['cluster'].isin(selected_clusters)) &
                (lineup_cluster_df['TEAM'].isin(selected_teams))
            ].copy()
            
            # Prepare display columns for summary statistics
            display_cols = ['Lineups', 'TEAM', 'cluster', 'archetype', 'GP', 'MIN', 'OffRtg', 'DefRtg', 'NetRtg', 
                           'AST%', 'AST/TO', 'AST Ratio', 'OREB%', 'DREB%', 'REB%', 'TO Ratio', 'eFG%', 'TS%', 'PACE', 'PIE']
            available_display_cols = [col for col in display_cols if col in filtered_lineups.columns]
            
            # Sort by NetRtg descending to show best lineups first
            if 'NetRtg' in filtered_lineups.columns:
                filtered_lineups_sorted = filtered_lineups.sort_values('NetRtg', ascending=False)
            else:
                filtered_lineups_sorted = filtered_lineups
            
            # Show table of lineups and their statistics - right after cluster description
            st.subheader("Lineups and Statistics")
            
            # Additional filters for the table
            col1, col2 = st.columns(2)
            with col1:
                min_net_rtg = st.slider(
                    "Minimum Net Rating",
                    min_value=float(filtered_lineups['NetRtg'].min()),
                    max_value=float(filtered_lineups['NetRtg'].max()),
                    value=float(filtered_lineups['NetRtg'].min()),
                    step=0.5
                )
            with col2:
                min_gp = st.slider(
                    "Minimum Games Played",
                    min_value=int(filtered_lineups['GP'].min()),
                    max_value=int(filtered_lineups['GP'].max()),
                    value=int(filtered_lineups['GP'].min()),
                    step=1
                )
            
            # Apply additional filters to the table
            filtered_summary = filtered_lineups_sorted[
                (filtered_lineups_sorted['NetRtg'] >= min_net_rtg) &
                (filtered_lineups_sorted['GP'] >= min_gp)
            ]
            
            # Show all lineups with all their stats
            st.dataframe(filtered_summary[available_display_cols], use_container_width=True, hide_index=True)
            
            # Download option
            csv = filtered_summary.to_csv(index=False)
            st.download_button(
                label="📥 Download Filtered Lineups as CSV",
                data=csv,
                file_name="lineup_clusters_filtered.csv",
                mime="text/csv"
            )
            
            # Visualizations (optional - can be collapsed or removed if not needed)
            with st.expander("📊 Visualizations", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    # Net Rating by cluster
                    fig_net = px.box(
                        filtered_lineups,
                        x='cluster',
                        y='NetRtg',
                        title="Net Rating Distribution by Cluster",
                        labels={'cluster': 'Cluster', 'NetRtg': 'Net Rating'}
                    )
                    st.plotly_chart(fig_net, use_container_width=True)
                
                with col2:
                    # Offensive vs Defensive Rating
                    fig_off_def = px.scatter(
                        filtered_lineups,
                        x='OffRtg',
                        y='DefRtg',
                        color='cluster',
                        hover_data=['Lineups', 'TEAM'],
                        title="Offensive vs Defensive Rating by Cluster",
                        labels={'OffRtg': 'Offensive Rating', 'DefRtg': 'Defensive Rating'}
                    )
                    st.plotly_chart(fig_off_def, use_container_width=True)
                
                # AST/TO vs eFG% scatter
                fig_ast = px.scatter(
                    filtered_lineups,
                    x='AST/TO',
                    y='eFG%',
                    color='cluster',
                    size='NetRtg',
                    hover_data=['Lineups', 'TEAM', 'NetRtg'],
                    title="AST/TO vs eFG% by Cluster",
                    labels={'AST/TO': 'Assist to Turnover Ratio', 'eFG%': 'Effective Field Goal %'}
                )
                st.plotly_chart(fig_ast, use_container_width=True)
        else:
            st.info("Please select at least one cluster and one team to view.")
    else:
        st.warning("Lineup cluster data not available. Please ensure 'df_lineups_with_clusters.csv' is in the directory.")

# Footer
st.markdown("---")
st.markdown("**Dashboard created with Streamlit** | Data: Dummy Basketball Statistics & NBA API & Cluster Analysis")

