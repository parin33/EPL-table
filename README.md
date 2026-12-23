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

## Match prediction (experiment, not shown in the app)

Several predictors were tested on the 110 finished matches of the 2026 season
with enough earlier games, using only information available before each match.

| Method | Accuracy | Log loss |
|---|---|---|
| Always predict a home win | 46.4% | |
| No skill (overall home/draw/away rates) | | 1.073 |
| Goal-difference formula | 41.8% | |
| Logistic regression on goal averages (trained on 2025) | 45.5% | |
| Elo rating, used as a rule | 44.5% | |
| **Logistic regression on Elo rating difference (trained on 2024 and 2025)** | **50.0%** | **1.023** |

Elo ratings were built from three earlier seasons in date order, so each rating
only contains earlier results. The feature set was chosen by training on 2024 and
testing on 2025, and the 2026 matches were scored once.

**Conclusion:** the Elo-based model beats the base rates by a small margin (log
loss 1.023 against 1.073), and the same pattern appeared on the 2025 test season.
The goal-average formula and model showed no clear edge. With 110 test matches,
accuracy differences of a few points are within noise, so the log loss comparison
is the more reliable one. Predictions are not shown in the app.

## Data sources

- Standings and matches: [football-data.org](https://www.football-data.org) (free tier)
- Last season's matches, used for training and backtesting: the same API with a `season` parameter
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
5. To run the prediction experiment (needs the token from step 3 and one extra package):
   ```
   pip install scikit-learn
   python prediction.py
   ```

## Project structure

```
api.py             fetches data (standings, matches, past seasons, FPL players), cached
calculations.py    the maths: points needed, status labels, form, summaries
prediction.py      prediction formula, logistic regression and backtests (not used by the app)
app.py             the Streamlit page
requirements.txt   dependencies of the app
```

Keeping fetching, calculations, prediction and display in separate files means a new feature usually adds one function and one column.

## Roadmap

- Revisit match prediction with more seasons and probability-based evaluation
- The other four major European leagues

## Notes

Qualification spots for European competitions can change from season to season and with cup results, so the colour zones are approximate.