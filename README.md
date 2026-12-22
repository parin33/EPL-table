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

## Match prediction (work in progress)

**Baseline formula.** A simple rule predicts each match from the two teams' average goals scored and conceded per game *before* the match date, plus a home-advantage term measured from the data. Only games played before the match are used, so the test does not peek at the result. Backtested on finished matches:

| Season | Matches tested | Formula | Always predict home win |
|---|---|---|---|
| 2025 | 330 | 44.5% | 42.1% |
| 2026 (so far) | 110 | 41.8% | 46.4% |

The formula shows no clear edge over always predicting a home win. With a few hundred matches, differences of a few percentage points are within noise. The parameters were fixed before seeing the results.

**Next:** a logistic regression model trained on 2025 and tested on 2026, compared against these baselines. Predictions are not shown in the app yet.

## Data sources

- Standings and matches: [football-data.org](https://www.football-data.org) (free tier)
- Last season's matches, used for backtesting: the same API with a `season` parameter
- Player form and injury news: the unofficial Fantasy Premier League API

The free football-data.org tier allows 10 calls per minute, so responses are cached (5 minutes for live data, 1 hour for past seasons). The two data sources can update at slightly different times, so the form column may briefly lag behind the standings after a match day. The Fantasy Premier League API is unofficial and undocumented, so it could change without notice. The app keeps working without it and shows a message in the player and news sections.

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
5. To run the prediction backtest (needs the token from step 3):
   ```
   python prediction.py
   ```

## Project structure

```
api.py             fetches data (standings, matches, past seasons, FPL players), cached
calculations.py    the maths: points needed, status labels, form, summaries
prediction.py      baseline prediction formula and backtest (not yet shown in the app)
app.py             the Streamlit page
requirements.txt   dependencies
```

Keeping fetching, calculations, prediction and display in separate files means a new feature usually adds one function and one column.

## Roadmap

- Logistic regression match prediction, compared against the baselines above
- Show predictions next to the fixtures
- The other four major European leagues

## Notes

Qualification spots for European competitions can change from season to season and with cup results, so the colour zones are approximate.