import streamlit as st
from calculations import (add_statuses, points_behind_leader, points_above_safety,
                          last_five, finished_matches, team_results, team_summary,
                          upcoming_matches, next_matchday, next_matches, players_to_watch,
                          fpl_team_id, avg_minutes, team_news)
from api import get_league_data, get_players, get_season_matches
from prediction import fit_predictor, fixture_probs, ELO_START

st.set_page_config(page_title="EPL Dashboard", page_icon="⚽", layout="wide")

st.title("⚽ Premier League Dashboard")
st.caption("Data: football-data.org · refreshes every 5 minutes")

# ---------- Settings (edit these if the European spots change) ----------
ZONES = [
    (4, "rgba(46, 204, 113, 0.25)", "🟩 Champions League"),
    (6, "rgba(52, 152, 219, 0.25)", "🟦 Europa League"),
    (7, "rgba(241, 196, 15, 0.25)", "🟨 Conference League"),
]
RELEGATION_FROM = 18
RELEGATION_COLOR = "rgba(231, 76, 60, 0.30)"

# ---------- Load data ----------
try:
    table, all_matches = get_league_data()
    done = finished_matches(all_matches)
except Exception as e:
    st.error(f"Couldn't load data: {e}")
    st.stop()

table = add_statuses(table)

# FPL data (optional: the page still works without it)
try:
    fpl = get_players()
    min_minutes = avg_minutes(fpl["elements"])
except Exception:
    fpl = None
    min_minutes = 0


# Match predictor (optional: the page still works without it)
@st.cache_data(ttl=3600)
def get_predictor(_current):
    """Fit the Elo model once an hour. The leading underscore tells Streamlit
    not to hash the (large) argument."""
    year = int(_current[0]["season"]["startDate"][:4])
    seasons = {y: get_season_matches(y) for y in (year - 3, year - 2, year - 1)}
    seasons[year] = _current
    return fit_predictor(seasons)


try:
    model, ratings = get_predictor(all_matches)
except Exception:
    model, ratings = None, None

team_ids = {r["team"]["name"]: r["team"]["id"] for r in table}
team_tlas = {r["team"]["name"]: r["team"]["tla"] for r in table}

up = upcoming_matches(all_matches)
nxt = next_matchday(up) if up else []


# ---------- Helpers ----------
def zone_color(pos):
    """Pick a row background colour from league position."""
    if pos >= RELEGATION_FROM:
        return RELEGATION_COLOR
    for last_pos, colour, _ in ZONES:
        if pos <= last_pos:
            return colour
    return "transparent"


def form_html(results):
    """Turn ['W', 'D', 'L'] into coloured HTML, one <span> per letter."""
    spans = []
    for letter in results:
        spans.append(f'<span class="{letter}">{letter}</span>')
    return " ".join(spans)


def watch_list(tla):
    """Players to watch for one club. Returns a list of dicts, or None if unavailable."""
    if fpl is None:
        return None
    fpl_id = fpl_team_id(tla, fpl["teams"])
    if fpl_id is None:
        return None
    return players_to_watch(fpl["elements"], fpl_id, min_minutes, n=3)


def news_list(tla):
    if fpl is None:
        return None
    fpl_id = fpl_team_id(tla, fpl["teams"])
    if fpl_id is None:
        return None
    return team_news(fpl["elements"], fpl_id)


def pct(x):
    return f"{x * 100:.0f}%"


def probs_for_match(m):
    """'Home / Draw / Away' text for a raw match dict."""
    p = fixture_probs(model, ratings, m["homeTeam"]["id"], m["awayTeam"]["id"])
    return f"{pct(p['H'])} / {pct(p['D'])} / {pct(p['A'])}"


def probs_for_team_row(row, team_id):
    """'Win / Draw / Loss' text from the selected team's side, for a next_matches row."""
    opp_id = team_ids[row["opponent"]]
    if row["venue"] == "H":
        p = fixture_probs(model, ratings, team_id, opp_id)
        win, lose = p["H"], p["A"]
    else:
        p = fixture_probs(model, ratings, opp_id, team_id)
        win, lose = p["A"], p["H"]
    return f"{pct(win)} / {pct(p['D'])} / {pct(lose)}"


# ---------- Tabs ----------
tab_table, tab_team, tab_pred = st.tabs(
    ["📊 Table", "🧑 Team & players", "🔮 Prediction"])

# =====================================================================
# Tab 1: standings and the next matchday
# =====================================================================
with tab_table:
    headers = ["Pos", "Team", "P", "W", "D", "L", "GF", "GA", "GD", "Pts",
               "Behind", "Vs safety", "Title", "Survival", "Form"]

    head_html = "".join(f"<th>{h}</th>" for h in headers)

    rows_html = ""
    for r in table:
        recent = last_five(done, r["team"]["id"])
        cells = [
            r["position"], r["team"]["name"], r["playedGames"], r["won"],
            r["draw"], r["lost"], r["goalsFor"], r["goalsAgainst"],
            r["goalDifference"], r["points"],
            points_behind_leader(r, table),
            points_above_safety(r, table),
            r["title"], r["survival"],
            form_html(recent),
        ]
        cells_html = "".join(f"<td>{c}</td>" for c in cells)
        rows_html += f'<tr style="background-color:{zone_color(r["position"])}">{cells_html}</tr>'

    css = """
<style>
.epl-table { width: 100%; border-collapse: collapse; font-size: 16px; }
.epl-table th, .epl-table td {
    text-align: center;
    padding: 10px 8px;
    border-bottom: 1px solid rgba(255,255,255,0.12);
}
.epl-table th { color: #00ff85; border-bottom: 2px solid #00ff85; }
.W { color: #2ecc71; font-weight: bold; }
.D { color: #95a5a6; font-weight: bold; }
.L { color: #e74c3c; font-weight: bold; }
</style>
"""

    html = f'{css}<table class="epl-table"><thead><tr>{head_html}</tr></thead><tbody>{rows_html}</tbody></table>'
    st.markdown(html, unsafe_allow_html=True)

    st.write("")
    legend = [label for _, _, label in ZONES] + ["🟥 Relegation"]
    st.markdown(" &nbsp; ".join(legend))
    st.caption("Qualification spots are approximate and can shift with cup results.")

    if nxt:
        st.subheader(f"Next up: Matchday {nxt[0]['matchday']}")
        fixtures = [
            {"Date": m["utcDate"][:10],
             "Home": m["homeTeam"]["name"],
             "Away": m["awayTeam"]["name"]}
            for m in nxt
        ]
        st.dataframe(fixtures, hide_index=True)

# =====================================================================
# Tab 2: one team's results, upcoming games, players and news
# =====================================================================
with tab_team:
    chosen = st.selectbox("Pick a team", sorted(team_ids), key="team_pick")

    team_id = team_ids[chosen]
    results = team_results(done, team_id)
    summary = team_summary(results)
    h = summary["home"]
    a = summary["away"]
    wins = h["W"] + a["W"]
    draws = h["D"] + a["D"]
    losses = h["L"] + a["L"]
    gd = summary["gf"] - summary["ga"]
    gd_text = f"+{gd}" if gd > 0 else str(gd)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Played", summary["played"])
    c2.metric("Record (W-D-L)", f"{wins}-{draws}-{losses}")
    c3.metric("Goals (GF-GA)", f"{summary['gf']}-{summary['ga']}")
    c4.metric("Goal Diff", gd_text)

    st.write(
        f"**Home:** {h['W']}W {h['D']}D {h['L']}L | "
        f"**Away:** {a['W']}W {a['D']}D {a['L']}L"
    )

    st.markdown("**Results**")
    st.dataframe(results, hide_index=True)

    st.markdown("**Upcoming**")
    st.dataframe(next_matches(all_matches, team_id, n=5), hide_index=True)

    st.markdown("**Players to watch**")
    mine = watch_list(team_tlas[chosen])
    if mine is None:
        st.info("Player data is unavailable right now.")
    else:
        st.dataframe(mine, hide_index=True)
        st.caption(f"Players need at least {min_minutes} minutes to be listed.")

    upcoming = next_matches(all_matches, team_id, n=1)
    if upcoming:
        nxt_game = upcoming[0]
        opp_name = nxt_game["opponent"]
        date_text = nxt_game["date"]
        venue_text = "home" if nxt_game["venue"] == "H" else "away"
        st.markdown(f"**Opponent to watch: {opp_name} ({date_text}, {venue_text})**")
        opp_players = watch_list(team_tlas[opp_name])
        if opp_players is None:
            st.info("Player data is unavailable right now.")
        else:
            st.dataframe(opp_players, hide_index=True)

    st.markdown("**Team news**")
    news = news_list(team_tlas[chosen])
    if news is None:
        st.info("Player data is unavailable right now.")
    elif not news:
        st.caption("No injury or suspension news for this team.")
    else:
        st.dataframe(news, hide_index=True)

# =====================================================================
# Tab 3: Elo model, probabilities and ratings
# =====================================================================
with tab_pred:
    st.caption("Experimental. An Elo-rating model with a small edge over base rates "
               "on past seasons. Not betting advice.")

    if model is None or ratings is None:
        st.info("The prediction model is unavailable right now.")
    else:
        if nxt:
            st.subheader(f"Matchday {nxt[0]['matchday']}: win probabilities")
            pred_fixtures = [
                {"Date": m["utcDate"][:10],
                 "Home": m["homeTeam"]["name"],
                 "Away": m["awayTeam"]["name"],
                 "Home / Draw / Away": probs_for_match(m)}
                for m in nxt
            ]
            st.dataframe(pred_fixtures, hide_index=True)

        st.subheader("A team's next five games")
        pred_team = st.selectbox("Pick a team", sorted(team_ids), key="pred_pick")
        pred_rows = next_matches(all_matches, team_ids[pred_team], n=5)
        for row in pred_rows:
            row["Win / Draw / Loss"] = probs_for_team_row(row, team_ids[pred_team])
        st.dataframe(pred_rows, hide_index=True)
        st.caption("Probabilities are from the selected team's side.")

        st.subheader("Elo ratings")
        ranked = sorted(table,
                        key=lambda r: ratings.get(r["team"]["id"], ELO_START),
                        reverse=True)
        elo_table = [
            {"Elo rank": i,
             "Team": r["team"]["name"],
             "Elo": round(ratings.get(r["team"]["id"], ELO_START)),
             "League position": r["position"],
             "Points": r["points"]}
            for i, r in enumerate(ranked, start=1)
        ]
        st.dataframe(elo_table, hide_index=True)
        st.caption(
            "Elo rates teams by results against opponents. Every team starts at 1500, "
            "gains points for results better than expected and loses them for worse. "
            "Ratings are built from the last three seasons plus this one. A 100-point "
            "gap means the stronger side is expected to score about 64% of the points "
            "(a win counts 1, a draw 0.5), before home advantage."
        )

        with st.expander("How good is the model?"):
            st.write(
                "Tested on 110 finished matches of the 2026 season, using only "
                "information available before each match (log loss: lower is better):"
            )
            st.write("- No skill (always the overall home/draw/away rates): 1.073")
            st.write("- This model (logistic regression on the Elo difference): 1.023")
            st.write(
                "A small but consistent edge: the same pattern appeared on the 2025 "
                "season. With only 110 test matches, small gaps are within noise."
            )