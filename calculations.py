# calculations.py
# Purpose: all the maths for "what does each team need?"
# This file has NO Streamlit display code, only calculations.

TOTAL_GAMES = 38          # games per team in a Premier League season
RELEGATION_LINE = 17      # 17th place is the last safe position


# ---------- Building block 1: one team's numbers ----------
def games_left(row):
    """Return how many games this team still has to play."""
    return TOTAL_GAMES - row['playedGames']

def max_points(row):
    """Return the most points this team can still finish with."""
    return games_left(row)*3 + row['points']


# ---------- Building block 2: reference points in the table ----------
def leader_points(table):
    """Return the current points of the team in 1st place."""
    point = []
    for row in table:
        team_point = row['points']
        point.append(team_point)
    return max(point) 


def safety_points(table):
    """Return the current points of the team in 17th place."""
    return table[RELEGATION_LINE - 1]['points']

def points_behind_leader(row,table):
    """How many points to leader"""
    diff = leader_points(table) - row['points']
    if diff == 0:
        return '-'
    else: return diff

def points_above_safety(row,table):
    """How many points to safety"""
    return row['points'] - safety_points(table)
# ---------- Building block 3: the status of one team ----------
def best_rival_max(row, table):
    """Highest max_points among all the OTHER teams."""
    return max(max_points(r) for r in table
               if r['team']['name'] != row['team']['name'])


def title_status(row, table):
    """Where does this team stand in the title race?"""
    if row['points'] > best_rival_max(row, table):
        return 'Champion'
    if max_points(row) < leader_points(table):
        return 'Out of title race'
    if row['position'] in range(18,21):
        return 'Relegation Zone'
    return 'Title race'


def survival_status(row, table):
    """Where does this team stand in the fight against relegation?"""
    if max_points(row) < safety_points(table):
        return 'Relegated'
    bottom_three_max = max(max_points(r) for r in table
                           if r['position'] > RELEGATION_LINE)
    if row['points'] > bottom_three_max:
        return 'Safe'
    return 'Not yet safe'


def add_statuses(table):
    """Add a 'title' and a 'survival' label to each row."""
    for row in table:
        row['title'] = title_status(row, table)
        row['survival'] = survival_status(row, table)
    return table

def finished_matches(matches):
    fin = []
    for m in matches:
        if m['status'] == 'FINISHED':
            fin.append(m)
    return fin

def result_for_team(m, team_id):
    if team_id == m["homeTeam"]['id']:
        if m['score']['fullTime']['home'] > m['score']['fullTime']['away']:
            return 'W'
        elif m['score']['fullTime']['home'] == m['score']['fullTime']['away']:
            return 'D'
        else: return 'L'
    if team_id == m["awayTeam"]['id']:
        if m['score']['fullTime']['home'] > m['score']['fullTime']['away']:
            return 'L'
        elif m['score']['fullTime']['home'] == m['score']['fullTime']['away']:
            return 'D'
        else: return 'W'
    return None

def last_five(matches, team_id):
    last_5 = []
    for m in matches:
        if m['status'] == 'FINISHED' and team_id in (m["homeTeam"]["id"],m["awayTeam"]["id"]):
            last_5.append(m)
    last_five = sorted(last_5 , key= lambda m:m['utcDate'], reverse=True)
    last_five_WDL = []
    for m in last_five:
        last_five_WDL.append(result_for_team(m,team_id))
        if len(last_five_WDL) == 5:
            break
    return last_five_WDL[::-1]

def team_results(matches, team_id):
    result0 = []
    for m in matches:
        result = {}
        if m['status'] == 'FINISHED' and team_id in (m["homeTeam"]["id"],m["awayTeam"]["id"]):
            result['date'] = m["utcDate"][:10]
            if team_id == m["homeTeam"]["id"]:
                result['venue'] = "H"
                result['opponent'] = m['awayTeam']["name"]
            else : 
                result['venue'] = "A"
                result['opponent'] = m['homeTeam']["name"]
            if team_id == m["homeTeam"]['id']:
                result['goals_for'] = m['score']['fullTime']['home']
                result['goals_against'] = m['score']['fullTime']['away']
            elif team_id == m["awayTeam"]['id']:
                result['goals_for'] = m['score']['fullTime']['away']
                result['goals_against'] = m['score']['fullTime']['home']
            result['result'] = result_for_team(m, team_id)
            result0.append(result)
    result0 = sorted(result0,key = lambda m:m['date'],reverse= True)
    return result0

def team_summary(results):
    results1 = {}
    results1['played'] = 0
    results1['gf'] = 0
    results1['ga'] = 0
    results1['home'] = {'W':0,'D':0,'L':0}
    results1['away'] = {'W':0,'D':0,'L':0}
    for m in results:
        results1['played'] += 1
        results1['gf'] += m["goals_for"]
        results1['ga'] += m["goals_against"]
        if m['venue'] == 'H':
            if m['result'] == 'W':
                results1['home']['W'] += 1
            elif m['result'] == 'D':
                results1['home']['D'] += 1
            else: results1['home']['L'] += 1
        if m['venue'] == 'A':
            if m['result'] == 'W':
                results1['away']['W'] += 1
            elif m['result'] == 'D':
                results1['away']['D'] += 1
            else: results1['away']['L'] += 1
    return results1

def upcoming_matches(matches):
    up = []
    for m in matches:
        if m['status'] == 'TIMED':
            up.append(m)        
    return sorted(up,key = lambda m:m["utcDate"])

def next_matchday(upcoming_m):
    next_ = min([e['matchday'] for e in upcoming_m])
    matches = []
    for e in upcoming_m:
        if e['matchday'] == next_:
            matches.append(e)
    return matches

def next_matches(matches, team_id, n):
    up = upcoming_matches(matches)
    next_m = []
    for m in up :
        if len(next_m) == n: break
        next_m1 = {}
        if team_id in (m["homeTeam"]["id"],m["awayTeam"]["id"]):
            next_m1['date'] = m["utcDate"][:10]
            if team_id == m["homeTeam"]["id"]:
                next_m1['venue'] = 'H'
                next_m1['opponent'] = m["awayTeam"]['name']
            else: 
                next_m1['venue'] = 'A'
                next_m1['opponent'] = m["homeTeam"]['name']
            next_m.append(next_m1)
    return next_m

FD_TO_FPL = {"NOT": "NFO"}

def fpl_code(tla):
    """Convert a football-data.org tla to the FPL short_name."""
    return FD_TO_FPL.get(tla, tla)

def fpl_team_id(tla, fpl_teams):
    Fpl_tla = fpl_code(tla)
    for t in fpl_teams:
        if Fpl_tla == t['short_name']:
            return t['id']

def players_to_watch(elements, fpl_id, min_minutes, n=3):

    squad = []
    for p in elements:
        if p['team'] == fpl_id:
            squad.append(p)

    fit = []
    for p in squad:
        if p['status'] == 'a' and p['minutes'] >= min_minutes:
            fit.append(p)
    fit = sorted(fit,key = lambda m:float(m['form']) , reverse=True)

    result = []
    for p in fit:         
        pla = {}
        pla['name'] = p["web_name"]
        pla['form'] = round(float(p['form']),1)
        pla['minutes'] = p['minutes']
        pla['goals_scored'] = p['goals_scored']
        pla['assists'] = p['assists']
        result.append(pla)

    return result[:n]

def avg_minutes(elements):

    played = []
    for p in elements:
        if p["minutes"] > 0: 
            played.append(p['minutes'])
    if sum(played) == 0:
        return 0
    return round(sum(played)/len(played))


# ---------- Test area: only runs with `python calculations.py` ----------
if __name__ == "__main__":
    from api import get_standings,get_matches,get_players
    matches = get_matches()
    done = finished_matches(matches)
    data = get_players()
    table = get_standings()
    x = fpl_code('ARS')
    print(x)
    print(fpl_team_id(x,data['teams']))
    print(fpl_team_id('ARS', data['teams']))   # expect 1
    print(fpl_team_id('NOT', data['teams']))   # the only translated club
    fpl_teams = data["teams"]
    print([t["name"] for t in fpl_teams if t["id"] == 18])   # expect ['Nott'm Forest'] or similar
    elements = data["elements"]
    fake = [
    {"web_name": "A", "team": 1, "status": "a", "minutes": 900, "form": "8.0", "goals_scored": 5, "assists": 1},
    {"web_name": "B", "team": 1, "status": "i", "minutes": 900, "form": "9.0", "goals_scored": 6, "assists": 2},
    {"web_name": "C", "team": 1, "status": "a", "minutes": 100, "form": "7.0", "goals_scored": 1, "assists": 0},
    {"web_name": "D", "team": 2, "status": "a", "minutes": 900, "form": "6.0", "goals_scored": 3, "assists": 3},
    ]
    print(players_to_watch(fake, 1, 632, n=3))
    for r in table:
        if fpl_team_id(r["team"]["tla"], data["teams"]) is None:
            print("No match for", r["team"]["name"])

    print(avg_minutes([{"minutes": 900}, {"minutes": 300}, {"minutes": 0}]))  # expect 600
    print(avg_minutes([{"minutes": 0}]))                                      # expect 0, not a crash
    print(avg_minutes(data["elements"]))                                      # expect 632
    print([(p["web_name"], p["status"], p["news"], p["form"]) for p in data["elements"] if p["web_name"] == "Eze"])
    print(avg_minutes(data["elements"]))
    print([(p["web_name"], p["minutes"]) for p in data["elements"] if p["web_name"] == "Eze"])