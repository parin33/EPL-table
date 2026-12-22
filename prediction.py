from calculations import finished_matches
from api import get_matches,get_league_data,get_season_matches
from sklearn.linear_model import LogisticRegression

done = finished_matches(get_matches())

DEFAULT_HOME_ADVANTAGE = 0.3    
FALLBACK_MATCHES = 30           
DRAW_BAND = 0.4
MIN_GAMES = 5

def actual_result(m):
    if m["score"]["fullTime"]["home"] > m["score"]["fullTime"]["away"]:
        return 'H'
    elif m["score"]["fullTime"]["home"] < m["score"]["fullTime"]["away"]:
        return 'A'
    else: return 'D'

def team_stats_before(matches, team_id, before_date):
    games = 0
    scored = 0
    conceded = 0
    for m in matches:
        if team_id in (m['homeTeam']['id'],m['awayTeam']['id']) and m["utcDate"] < before_date:
            games += 1
            if team_id == m['homeTeam']['id']:
                scored += m['score']['fullTime']['home']
                conceded += m['score']['fullTime']['away']
            else:
                scored += m['score']['fullTime']['away']
                conceded += m['score']['fullTime']['home']
    if games == 0: 
        return {"games": 0, "gf": 0, "ga": 0}
    return {"games": games, "gf": scored/games, "ga": conceded/games}

def team_strength(stats):
    return stats["gf"] - stats["ga"]

def home_advantage(matches, before_date):
    diff = 0
    n_match = 0
    for m in finished_matches(matches):
        if m['utcDate'] < before_date:
            n_match += 1
            diff += (m['score']['fullTime']['home'] - m['score']['fullTime']['away'])
    if n_match < FALLBACK_MATCHES:
        return DEFAULT_HOME_ADVANTAGE
    return diff/n_match

def predict_match(matches, home_id, away_id, date):
    home_stats = team_stats_before(matches, home_id, date)
    away_stats = team_stats_before(matches, away_id, date)
    home_strength = team_strength(home_stats)
    away_strength = team_strength(away_stats)
    if home_stats["games"] < MIN_GAMES or away_stats["games"] < MIN_GAMES:
        return None
    diff = home_strength - away_strength + home_advantage(matches,date)
    if diff > DRAW_BAND:
        return 'H'
    if diff < -1*DRAW_BAND :
        return 'A'
    else:
        return 'D'
    
def backtest(matches):
    matches = finished_matches(matches)
    tested = 0
    hits = 0
    home_hits = 0
    for m in matches:
        guess = predict_match(matches, m["homeTeam"]["id"], m["awayTeam"]["id"], m["utcDate"])
        if guess is None: 
            continue
        tested += 1
        if guess == actual_result(m):
            hits += 1
        if actual_result(m) == "H":
            home_hits += 1
    if tested == 0:
        return None
    return {'tested':tested,'formula accuracy':hits/tested*100,'always home accuracy': home_hits/tested*100}

def build_rows(matches):
    matches = finished_matches(matches)
    rows = []
    for m in matches:
        h = team_stats_before(matches, m["homeTeam"]["id"], m["utcDate"])
        a = team_stats_before(matches, m["awayTeam"]["id"], m["utcDate"])
        if h["games"] < MIN_GAMES or a["games"] < MIN_GAMES:
            continue
        rows.append([h["gf"], h["ga"], a["gf"], a["ga"], actual_result(m)])
    return rows

def train_model(rows):
    X = [e[:-1] for e in rows]
    y = [e[-1] for e in rows]
    model = LogisticRegression()
    model.fit(X, y)
    return model

def model_accuracy(model, rows):
    X = [e[:-1] for e in rows]
    y = [e[-1] for e in rows]
    guesses = model.predict(X)
    hit = 0
    for i in range(len(guesses)):
        if guesses[i] == y[i]:
            hit += 1
    return hit/len(guesses)*100

if __name__ == "__main__":
    # ---------- fake-data helpers ----------
    def fm(date, home, away, hs, as_):
        return {"utcDate": date, "status": "FINISHED",
                "homeTeam": {"id": home}, "awayTeam": {"id": away},
                "score": {"fullTime": {"home": hs, "away": as_}}}

    def build(team_id, gf, ga, n):
        """n matches for one team, alternating home and away, always gf-ga."""
        out = []
        for i in range(n):
            date = f"2026-08-{i + 1:02d}T12:00:00Z"
            if i % 2 == 0:
                out.append(fm(date, team_id, 100 + i, gf, ga))
            else:
                out.append(fm(date, 100 + i, team_id, ga, gf))
        return out

    league = (build(1, 3, 0, 6)      # team 1: strong
              + build(2, 0, 3, 6)    # team 2: weak
              + build(3, 1, 1, 6)    # teams 3 and 4: identical
              + build(4, 1, 1, 6)
              + build(5, 1, 0, 2))   # team 5: only 2 games
    end = "2026-09-30T00:00:00Z"

    # ---------- predict_match ----------
    from api import get_matches, get_season_matches
    train = build_rows(get_season_matches(2025))
    test = build_rows(get_matches())
    print(len(train), len(test))
    model = train_model(train)
    print(model_accuracy(model, test))
    from collections import Counter
    guesses = model.predict([e[:-1] for e in test])
    print(Counter(guesses))                 # what the model predicts
    print(Counter(e[-1] for e in test))     # what actually happened