# Basketball Analytics Dashboard

A Streamlit dashboard displaying dummy basketball statistics including player stats, team performance, and game results.

## Features

- **Player Statistics**: View individual player performance metrics including points, rebounds, assists, and shooting percentages
- **Team Statistics**: League standings, team offensive/defensive ratings, and win percentages
- **Game Results**: Recent game scores and statistics
- **Advanced Analytics**: Player efficiency analysis, triple-double potential, and team comparison radar charts

## Installation

1. Make sure you have Python 3.8 or higher installed on your system.

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install streamlit pandas plotly numpy
```

## Running the Dashboard

To run the dashboard locally, use one of the following commands:

**Option 1 (if streamlit is in your PATH):**
```bash
streamlit run basketball_dashboard.py
```

**Option 2 (using Python module, recommended if streamlit command is not found):**
```bash
python3 -m streamlit run basketball_dashboard.py
```

The dashboard will automatically open in your default web browser at `http://localhost:8501`.

If it doesn't open automatically, you can manually navigate to that URL in your browser.

## Usage

- Use the sidebar filters to filter players by team, position, and minimum PPG
- Navigate between different tabs to view various statistics
- Interactive charts allow you to hover for more details and zoom in/out
- All data is generated dynamically using dummy data

## Stopping the Dashboard

To stop the dashboard, press `Ctrl+C` in the terminal where Streamlit is running.

