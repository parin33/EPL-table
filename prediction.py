from calculations import finished_matches
from api import get_matches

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
    print(predict_match(league, 1, 2, end))   # expect H  (strong home v weak away)
    print(predict_match(league, 2, 1, end))   # expect A  (roles swapped)
    print(predict_match(league, 3, 4, end))   # expect D  (identical teams)
    print(predict_match(league, 5, 1, end))   # expect None (team 5 has 2 games)

    # ---------- home_advantage ----------
    print(home_advantage(league, end))        # expect 0.3 (only 26 matches, below 30)
    thirty = [fm(f"2026-08-{i + 1:02d}T12:00:00Z", 1, 2, 2, 1) for i in range(30)]
    print(home_advantage(thirty, end))                       # expect 1.0 (every home win by 1)
    print(home_advantage(thirty, "2026-08-16T00:00:00Z"))    # expect 0.3 (only 15 count)
   