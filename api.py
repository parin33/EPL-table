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

@st.cache_data(ttl=3600)      # last season never changes, so cache it longer
def get_season_matches(season, league="PL"):
    # TODO: the same request as get_matches, with params={"season": season}
    # TODO: raise_for_status(), then return the list under the "matches" key
    r = requests.get(
            f"{BASE}/competitions/{league}/matches",
            headers={"X-Auth-Token": st.secrets["API_KEY"]},
            params={"season": season},
            timeout=10,
        )
    r.raise_for_status()
    return r.json()["matches"]

if __name__ == "__main__":
    data = get_players()
    table = get_standings()
    m = get_season_matches(2025)
    print(len(m))                                  # expect 380
    print(set(x["status"] for x in m))             # expect {'FINISHED'}