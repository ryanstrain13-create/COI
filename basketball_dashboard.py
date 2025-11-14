import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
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

# Main dashboard
tab1, tab2, tab3, tab4 = st.tabs(["📊 Player Stats", "🏆 Team Stats", "🎮 Game Results", "📈 Analytics"])

with tab1:
    st.header("Player Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Players", len(filtered_players))
    with col2:
        st.metric("Avg PPG", f"{filtered_players['PPG'].mean():.1f}")
    with col3:
        st.metric("Avg RPG", f"{filtered_players['RPG'].mean():.1f}")
    with col4:
        st.metric("Avg APG", f"{filtered_players['APG'].mean():.1f}")
    
    st.subheader("Top Performers")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top scorers
        top_scorers = filtered_players.nlargest(10, "PPG")[["Player", "Team", "PPG", "RPG", "APG"]]
        st.write("**Top 10 Scorers (PPG)**")
        st.dataframe(top_scorers, use_container_width=True, hide_index=True)
    
    with col2:
        # Most efficient
        top_efficient = filtered_players.nlargest(10, "Efficiency")[["Player", "Team", "Efficiency", "PPG", "RPG", "APG"]]
        st.write("**Top 10 Most Efficient Players**")
        st.dataframe(top_efficient, use_container_width=True, hide_index=True)
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # PPG vs RPG scatter
        fig_scatter = px.scatter(
            filtered_players,
            x="PPG",
            y="RPG",
            color="Position",
            size="APG",
            hover_data=["Player", "Team"],
            title="Points vs Rebounds by Position",
            labels={"PPG": "Points Per Game", "RPG": "Rebounds Per Game"}
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    with col2:
        # Shooting percentages
        shooting_data = filtered_players[["Player", "FG%", "3P%", "FT%"]].melt(
            id_vars="Player",
            var_name="Shot Type",
            value_name="Percentage"
        )
        fig_shooting = px.bar(
            shooting_data.head(30),
            x="Player",
            y="Percentage",
            color="Shot Type",
            title="Shooting Percentages (Top 10 Players)",
            barmode="group"
        )
        fig_shooting.update_xaxes(tickangle=45)
        st.plotly_chart(fig_shooting, use_container_width=True)
    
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

# Footer
st.markdown("---")
st.markdown("**Dashboard created with Streamlit** | Data: Dummy Basketball Statistics")

