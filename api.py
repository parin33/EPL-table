import requests
import streamlit as st

BASE = "https://api.football-data.org/v4"

def get_standings(league="PL"):
    r = requests.get(
        f"{BASE}/competitions/{league}/standings",
        headers={"X-Auth-Token": st.secrets["API_KEY"]},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["standings"][0]["table"]

def get_matches(league="PL"):
    r = requests.get(
        f"{BASE}/competitions/{league}/matches",
        headers={"X-Auth-Token": st.secrets["API_KEY"]},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["matches"]

@st.cache_data(ttl=300)
def get_players(league="PL"):
    r = requests.get(
            f"https://fantasy.premierleague.com/api/bootstrap-static/",
            timeout=10,
        )
    r.raise_for_status()
    return r.json()

@st.cache_data(ttl=300)
def get_league_data(league="PL"):
    return get_standings(league), get_matches(league)

if __name__ == "__main__":
    data = get_players()
    table = get_standings()
    tla = []
    for r in table:
        tla.append(r["team"]["tla"])
    tla1 = []
    for t in data['teams']:
        tla1.append(t["short_name"])
    print(set(tla) - set(tla1))
    print(set(tla1) - set(tla))