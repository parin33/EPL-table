from calculations import finished_matches
from api import get_matches,get_league_data,get_season_matches
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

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

# ---------- Elo ----------
ELO_START = 1500
ELO_K = 20          # how fast ratings move
ELO_HOME = 65       # home bonus, in rating points
ELO_BAND = 0.1      # how close to 0.5 counts as a draw
# Typical values chosen before testing. Do not tune them on the 2026 matches.

def elo_expected(r_home, r_away):
    """Expected score for the home side (0 to 1), including the home bonus."""
    return 1 / (1 + 10 ** ((r_away - (r_home + ELO_HOME)) / 400))

def elo_update(ratings, m):
    """Update the ratings dict in place after one finished match."""
    home_id = m["homeTeam"]["id"]
    away_id = m["awayTeam"]["id"]
    r_home = ratings.get(home_id, ELO_START)
    r_away = ratings.get(away_id, ELO_START)

    expected = elo_expected(r_home, r_away)
    actual = {"H": 1, "D": 0.5, "A": 0}[actual_result(m)]
    change = ELO_K * (actual - expected)

    ratings[home_id] = r_home + change
    ratings[away_id] = r_away - change

def elo_guess(expected):
    """Turn an expected score into H, D or A."""
    if expected > 0.5 + ELO_BAND:
        return "H"
    if expected < 0.5 - ELO_BAND:
        return "A"
    return "D"

def elo_rows(matches_by_season):
    """matches_by_season: {2023: [...], 2024: [...], ...}.
    Walks through ALL matches in date order. For each one it records the two
    ratings BEFORE the match, and only then learns from the result."""
    games = []
    for season, ms in matches_by_season.items():
        for m in finished_matches(ms):
            games.append((season, m))
    games.sort(key=lambda g: g[1]["utcDate"])

    ratings = {}
    rows = []
    for season, m in games:
        rows.append({
            "id": m.get("id"),
            "season": season,
            "elo_home": ratings.get(m["homeTeam"]["id"], ELO_START),
            "elo_away": ratings.get(m["awayTeam"]["id"], ELO_START),
            "result": actual_result(m),
        })
        elo_update(ratings, m)      # update AFTER recording, never before
    return rows

def kept_match_ids(matches):
    """Ids of the matches build_rows keeps (both teams have MIN_GAMES earlier games).
    Lets Elo be scored on exactly the same test matches as the other methods."""
    matches = finished_matches(matches)
    ids = set()
    for m in matches:
        h = team_stats_before(matches, m["homeTeam"]["id"], m["utcDate"])
        a = team_stats_before(matches, m["awayTeam"]["id"], m["utcDate"])
        if h["games"] >= MIN_GAMES and a["games"] >= MIN_GAMES:
            ids.add(m["id"])
    return ids

def elo_accuracy(rows, season, only_ids=None):
    """Accuracy of the plain Elo rule (no ML) on one season, optionally on given match ids."""
    tested = 0
    hits = 0
    for r in rows:
        if r["season"] != season:
            continue
        if only_ids is not None and r["id"] not in only_ids:
            continue
        tested += 1
        if elo_guess(elo_expected(r["elo_home"], r["elo_away"])) == r["result"]:
            hits += 1
    if tested == 0:
        return None
    return {"tested": tested, "elo accuracy": hits / tested * 100}

def elo_xy(rows, which, seasons, only_ids=None):
    """Features and labels from elo_rows, for the given seasons."""
    X, y = [], []
    for r in rows:
        if r["season"] not in seasons:
            continue
        if only_ids is not None and r["id"] not in only_ids:
            continue
        if which == "A":      # one feature: rating difference
            X.append([(r["elo_home"] - r["elo_away"]) / 400])
        else:                 # "B": both ratings
            X.append([r["elo_home"] / 400, r["elo_away"] / 400])
        y.append(r["result"])
    return X, y

def no_skill_log_loss(y_train, y_test):
    """Always predict the overall A/D/H rates of the training data."""
    classes = ["A", "D", "H"]
    rates = [y_train.count(c) / len(y_train) for c in classes]
    return log_loss(y_test, [rates] * len(y_test), labels=classes)

def fit_and_score(X_train, y_train, X_test, y_test):
    model = LogisticRegression()
    model.fit(X_train, y_train)
    guesses = model.predict(X_test)
    acc = sum(1 for g, a in zip(guesses, y_test) if g == a) / len(y_test) * 100
    ll = log_loss(y_test, model.predict_proba(X_test), labels=model.classes_)
    return {"accuracy": round(acc, 1), "log_loss": round(ll, 4)}

def current_ratings(matches_by_season):
    """Elo ratings after the last finished match of all seasons."""
    games = []
    for season, ms in matches_by_season.items():
        games.extend(finished_matches(ms))
    games.sort(key=lambda m: m["utcDate"])

    ratings = {}
    for m in games:
        elo_update(ratings, m)
    return ratings


def fit_predictor(matches_by_season):
    """Fit logistic regression on the Elo rating difference.
    The earliest season is only a warm-up for the ratings, so it is not used for training.
    Returns (model, current ratings)."""
    rows = elo_rows(matches_by_season)
    train_seasons = set(sorted(matches_by_season)[1:])
    X, y = elo_xy(rows, "A", train_seasons)
    model = LogisticRegression()
    model.fit(X, y)
    return model, current_ratings(matches_by_season)


def fixture_probs(model, ratings, home_id, away_id):
    """Probabilities {'H': .., 'D': .., 'A': ..} for a future match.
    A team with no rating yet (for example just promoted) starts at ELO_START."""
    r_home = ratings.get(home_id, ELO_START)
    r_away = ratings.get(away_id, ELO_START)
    diff = (r_home - r_away) / 400
    probs = model.predict_proba([[diff]])[0]
    return {c: float(p) for c, p in zip(model.classes_, probs)}

if __name__ == "__main__":
    from api import get_matches, get_season_matches

    seasons = {2023: get_season_matches(2023), 2024: get_season_matches(2024),
               2025: get_season_matches(2025), 2026: get_matches()}
    rows = elo_rows(seasons)
    test_ids = kept_match_ids(seasons[2026])

    Xtr, ytr = elo_xy(rows, "A", {2024, 2025})
    Xte, yte = elo_xy(rows, "A", {2026}, test_ids)
    print(fit_and_score(Xtr, ytr, Xte, yte))
    print("no skill", no_skill_log_loss(ytr, yte))
    print("always home", yte.count("H") / len(yte) * 100)