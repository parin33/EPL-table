# EPL Dashboard: data structure cheat sheet

Real examples from your own printouts, trimmed to the fields you use.
When in doubt, print one item: `print(table[0])`, `print(matches[0])`.

---

## 1. `table` (from `get_standings()`)

A **list of 20 dictionaries**, in league order. `table[0]` is 1st place.

```python
table[0] = {
    "position": 1,
    "team": {
        "id": 57,                  # football-data.org id
        "name": "Arsenal FC",
        "shortName": "Arsenal",
        "tla": "ARS",              # 3-letter code, the bridge to FPL
        "crest": "https://crests.football-data.org/57.png",
    },
    "playedGames": 15,
    "won": 10,
    "draw": 4,
    "lost": 1,
    "points": 34,
    "goalsFor": 25,
    "goalsAgainst": 12,
    "goalDifference": 13,

    # added by add_statuses(table):
    "title": "Title race",
    "survival": "Not yet safe",
}
```

Read it: `r["team"]["name"]`, `r["points"]`, `r["team"]["tla"]`.

---

## 2. `all_matches` (from `get_matches()`)

A **list of 380 dictionaries**: finished AND upcoming games.
`done = finished_matches(all_matches)` keeps only the finished ones (about 150 now).

### A finished match
```python
{
    "id": 560542,
    "utcDate": "2026-08-21T19:00:00Z",   # text, but sorts and compares correctly
    "status": "FINISHED",
    "matchday": 1,
    "homeTeam": {"id": 57,   "name": "Arsenal FC",       "shortName": "Arsenal",       "tla": "ARS"},
    "awayTeam": {"id": 1076, "name": "Coventry City FC", "shortName": "Coventry City", "tla": "COV"},
    "score": {
        "winner": "HOME_TEAM",
        "duration": "REGULAR",
        "fullTime": {"home": 3, "away": 0},
        "halfTime": {"home": 2, "away": 0},
    },
}
```

### An upcoming match
Same shape, but:
```python
"status": "TIMED",
"score": {"winner": None, "fullTime": {"home": None, "away": None}, ...}
```
Never read the score of an unplayed match. It is `None`.

Read it: `m["homeTeam"]["id"]`, `m["score"]["fullTime"]["home"]`, `m["utcDate"][:10]`.

---

## 3. Two lists you build from matches

### `team_results(done, team_id)` returns a list of small dicts, newest first
```python
{"date": "2026-12-13", "venue": "H", "opponent": "AFC Bournemouth",
 "goals_for": 4, "goals_against": 1, "result": "W"}
```

### `team_summary(results)` returns one dict
```python
{"played": 15, "gf": 25, "ga": 12,
 "home": {"W": 6, "D": 1, "L": 0},
 "away": {"W": 4, "D": 3, "L": 1}}
```

### `next_matches(all_matches, team_id, n)` returns a list of small dicts, soonest first
```python
{"date": "2026-12-20", "venue": "H", "opponent": "Manchester United FC"}
```

### `last_five(done, team_id)` returns a list of letters, oldest to newest
```python
["D", "D", "D", "D", "W"]
```

---

## 4. FPL data (from `get_players()`)

One dictionary. The keys you use:

```python
fpl = {
    "elements": [...],   # about 700 players
    "teams":    [...],   # 20 clubs
    ...
}
```

### One player in `fpl["elements"]`
```python
{
    "id": 1,
    "web_name": "Raya",
    "team": 1,                 # FPL team id (NOT the football-data.org id)
    "status": "a",             # a, d, i, s, u, n  (see below)
    "news": "",                # empty text = no news
    "form": "2.0",             # TEXT. Use float(p["form"]) to sort
    "minutes": 1329,
    "goals_scored": 0,
    "assists": 0,
    "total_points": 70,
    "chance_of_playing_next_round": 100,   # can be None
}
```

### Status codes (from your printout)
| Code | Meaning | Example |
|---|---|---|
| a | available | Raya |
| d | doubtful, with a percentage | Zubimendi, 75% |
| i | injured, with a return date | Saka, back 27 Dec |
| s | suspended, with an end date | Murillo (Forest), until 27 Dec |
| u | left the club | Martinelli, joined Al Hilal |
| n | ineligible for one game | Garnacho |

### One club in `fpl["teams"]`
```python
{"id": 1, "name": "Arsenal", "short_name": "ARS"}
```

---

## 5. The two ids (do not mix them up)

| | Arsenal | Where it lives |
|---|---|---|
| football-data.org id | 57 | `r["team"]["id"]` in `table`, `m["homeTeam"]["id"]` in matches |
| FPL id | 1 | `fpl["teams"]`, and `p["team"]` in `fpl["elements"]` |

The bridge: `tla` (3-letter code).
`fpl_team_id("ARS", fpl["teams"])` returns `1`.
Only exception so far: Forest is `NOT` in football-data.org and `NFO` in FPL, handled by `FD_TO_FPL`.

---

## 6. Dictionaries built in app.py

```python
team_ids  = {"Arsenal FC": 57, ...}        # name -> football-data.org id
team_tlas = {"Arsenal FC": "ARS", ...}     # name -> 3-letter code
```

---

## 7. How the pieces flow

```
get_league_data()  ->  table, all_matches      (cached together)
all_matches        ->  done (finished only)
done + team id     ->  last_five, team_results -> team_summary
all_matches + id   ->  next_matches

get_players()      ->  fpl                     (optional, own try/except)
tla                ->  fpl_team_id             -> FPL id
fpl + FPL id       ->  players_to_watch, team_news
```

---

## 8. Reading tips

- One `[...]` per level: `r["team"]["name"]`.
- A list item: `table[0]`. Last item: `table[-1]`.
- `KeyError: 'x'` means that key doesn't exist. Print the item and check the spelling.
- `form` and `points_per_game` are text. Convert with `float(...)` before comparing.
- Date text like `2026-12-19T12:30:00Z` compares correctly with `<`, `>` and `sorted(...)`.
- Always test a function on a tiny fake list first, then on the real data.
