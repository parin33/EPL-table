import requests
import streamlit as st

BASE = "https://api.football-data.org/v4"

@st.cache_data(ttl=300)  # remember the result for 5 minutes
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

if __name__ == "__main__":
    from calculations import last_five,finished_matches
    matches = get_matches()
    print(len(matches))
    print(set(m["status"] for m in matches))
    done = finished_matches(matches)
    print(len(done))
    print(done[0])
    done = finished_matches(matches)
    print(last_five(done, 57))