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

# ---------- Test area: only runs with `python calculations.py` ----------
if __name__ == "__main__":
    from api import get_standings,finished_matches

    table = get_standings()
    import copy
    fake = copy.deepcopy(table)
    for r in fake:
        r["playedGames"] = 37
    for r in add_statuses(fake):
        print(r["position"], r["team"]["name"], r["title"], r["survival"])
    fake = {"homeTeam": {"id": 57}, "awayTeam": {"id": 65},
            "score": {"fullTime": {"home": 2, "away": 1}}}
    print(result_for_team(fake, 57))   # expect 'W'
    print(result_for_team(fake, 65))   # expect 'L'
