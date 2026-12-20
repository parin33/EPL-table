# EPL Dashboard

A Streamlit dashboard for the Premier League. It shows the standings, what each team needs for the title or to stay up, recent form, results, upcoming fixtures, players to watch and team news.

Built in Python as a personal learning project.

## Features

- **Standings** with colour-coded zones (Champions League, Europa League, Conference League, relegation)
- **Points needed:** gap to the leader and to the relegation line, plus a title status and a survival status worked out from the maximum points each team can still reach
- **Form:** each team's last five results (W/D/L), oldest to newest
- **Team view:** pick a club to see its record, home and away split, and all its results
- **Fixtures:** the next matchday, and a team's next five games
- **Players to watch:** the in-form, available players of a club and of its next opponent
- **Team news:** injuries, doubts and suspensions for the chosen club

## Data sources

- Standings and matches: [football-data.org](https://www.football-data.org) (free tier)
- Player form and injury news: the unofficial Fantasy Premier League API

The free football-data.org tier allows 10 calls per minute, so responses are cached for 5 minutes. The two data sources can update at slightly different times, so the form column may briefly lag behind the standings after a match day. The Fantasy Premier League API is unofficial and undocumented, so it could change without notice. The app keeps working without it and shows a message in the player and news sections.

## Run it yourself

1. Install the packages:
   ```
   pip install -r requirements.txt
   ```
2. Get a free API token from [football-data.org](https://www.football-data.org/client/register).
3. Create a file called `.streamlit/secrets.toml` containing:
   ```
   API_KEY = "your_token_here"
   ```
   This file is listed in `.gitignore`. Never commit it.
4. Start the app:
   ```
   streamlit run app.py
   ```

## Project structure

```
api.py             fetches data (standings, matches, FPL players), cached
calculations.py    all the maths: points needed, status labels, form, summaries
app.py             the Streamlit page
requirements.txt   dependencies
```

Keeping fetching, calculations and display in separate files means a new feature usually adds one function and one column.

## Roadmap

- Match prediction
- The other four major European leagues

## Notes

Qualification spots for European competitions can change from season to season and with cup results, so the colour zones are approximate.
