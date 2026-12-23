import streamlit as st
from calculations import (add_statuses, points_behind_leader, points_above_safety,
                          last_five, finished_matches, team_results, team_summary,
                          upcoming_matches, next_matchday, next_matches, players_to_watch,
                          fpl_team_id, avg_minutes, team_news)
from api import get_league_data, get_players, get_season_matches
from prediction import fit_predictor, fixture_probs, ELO_START

st.set_page_config(page_title="EPL Table", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.block-container {
    padding-top: 3.5rem;
    padding-bottom: 3rem;
    max-width: 1180px;
}

.app-title {
    font-size: 1.5rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    margin: 0;
    line-height: 1.25;
}
.app-subtitle {
    font-size: 0.82rem;
    color: #888;
    margin: 0.25rem 0 1.25rem 0;
    font-family: 'JetBrains Mono', monospace;
}

.epl-wrap {
    overflow-x: auto;
    margin-top: 0.5rem;
}
.epl-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85rem;
    border: none !important;
}
.epl-table tr,
.epl-table th,
.epl-table td {
    border-left: none !important;
    border-right: none !important;
    border-top: none !important;
}
.epl-table th {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #888;
    text-align: center;
    padding: 10px 8px;
    border-bottom: 1px solid rgba(128, 128, 128, 0.25) !important;
}
.epl-table th.left, .epl-table td.left {
    text-align: left;
}
.epl-table td {
    text-align: center;
    padding: 9px 8px;
    border-bottom: 1px solid rgba(128, 128, 128, 0.12) !important;
    font-family: 'JetBrains Mono', monospace;
    font-variant-numeric: tabular-nums;
}
.epl-table td.team-cell {
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    text-align: left;
    padding-left: 12px;
}
.epl-table td.pts-cell {
    font-weight: 600;
}
.epl-table td.muted {
    color: #888;
}

.form-group {
    display: inline-flex;
    gap: 4px;
    align-items: center;
    justify-content: center;
}
.form-badge {
    display: inline-block;
    width: 18px;
    height: 18px;
    line-height: 18px;
    font-size: 0.65rem;
    font-weight: 600;
    border-radius: 3px;
    text-align: center;
    font-family: 'JetBrains Mono', monospace;
}
.W { background: rgba(34, 197, 94, 0.18); color: #22c55e; }
.D { background: rgba(148, 163, 184, 0.18); color: #94a3b8; }
.L { background: rgba(239, 68, 68, 0.18); color: #ef4444; }

.legend {
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    margin-top: 14px;
    font-size: 0.75rem;
    color: #888;
}
.legend-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
}
.legend-bar {
    width: 10px;
    height: 3px;
    border-radius: 1px;
    display: inline-block;
}

.section-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #888;
    margin: 2rem 0 0.75rem 0;
}

.match-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
}
.match-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 12px;
    border: 1px solid rgba(128, 128, 128, 0.14);
    border-radius: 6px;
    font-size: 0.84rem;
    gap: 10px;
}
.match-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
}
.match-date {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #888;
    white-space: nowrap;
}
.venue-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    padding: 2px 5px;
    border-radius: 3px;
    background: rgba(128, 128, 128, 0.16);
    color: #bbb;
    white-space: nowrap;
}
.match-opp {
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.match-right {
    display: flex;
    align-items: center;
    gap: 10px;
    white-space: nowrap;
}
.match-score {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}

[data-testid="stMetric"] {
    border: 1px solid rgba(128, 128, 128, 0.18);
    border-radius: 6px;
    padding: 12px 16px;
}
[data-testid="stMetricLabel"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.45rem;
    font-weight: 500;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="app-title">Premier League</div>', unsafe_allow_html=True)
st.markdown('<div class="app-subtitle">football-data.org · refreshes every 5m</div>', unsafe_allow_html=True)

ZONES = [
    (4, "#22c55e", "Champions League"),
    (6, "#3b82f6", "Europa League"),
    (7, "#eab308", "Conference League"),
]
RELEGATION_FROM = 18
RELEGATION_COLOR = "#ef4444"

try:
    table, all_matches = get_league_data()
    done = finished_matches(all_matches)
except Exception as e:
    st.error(f"Couldn't load data: {e}")
    st.stop()

table = add_statuses(table)

try:
    fpl = get_players()
    min_minutes = avg_minutes(fpl["elements"])
except Exception:
    fpl = None
    min_minutes = 0


@st.cache_data(ttl=3600)
def get_predictor(_current):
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


def zone_accent(pos):
    if pos >= RELEGATION_FROM:
        return RELEGATION_COLOR
    for last_pos, colour, _ in ZONES:
        if pos <= last_pos:
            return colour
    return "transparent"


def form_html(results):
    spans = "".join(f'<span class="form-badge {letter}">{letter}</span>' for letter in results)
    return f'<div class="form-group">{spans}</div>'


def watch_list(tla):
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


def render_table_html(rows):
    if not rows:
        return
    headers = list(rows[0].keys())
    head_html = "".join(
        f'<th class="{"left" if i == 0 else ""}">{h}</th>'
        for i, h in enumerate(headers)
    )
    body_html = ""
    for row in rows:
        cells = "".join(
            f'<td class="{"team-cell" if isinstance(row[h], str) and i == 0 else ""}">{row[h]}</td>'
            for i, h in enumerate(headers)
        )
        body_html += f"<tr>{cells}</tr>"

    st.markdown(
        f'<div class="epl-wrap"><table class="epl-table">'
        f'<thead><tr>{head_html}</tr></thead>'
        f'<tbody>{body_html}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def render_results_html(rows):
    if not rows:
        st.caption("No finished matches yet.")
        return
    accent_map = {"W": "#22c55e", "D": "#64748b", "L": "#ef4444"}
    items = []
    for r in rows:
        res = r["result"]
        accent = accent_map.get(res, "transparent")
        items.append(
            f'<div class="match-row" style="border-left: 3px solid {accent};">'
            f'  <div class="match-left">'
            f'    <span class="match-date">{r["date"]}</span>'
            f'    <span class="venue-pill">{r["venue"]}</span>'
            f'    <span class="match-opp">{r["opponent"]}</span>'
            f'  </div>'
            f'  <div class="match-right">'
            f'    <span class="match-score">{r["goals_for"]} - {r["goals_against"]}</span>'
            f'    <span class="form-badge {res}">{res}</span>'
            f'  </div>'
            f'</div>'
        )
    st.markdown(f'<div class="match-list">{"".join(items)}</div>', unsafe_allow_html=True)


def render_upcoming_html(rows):
    if not rows:
        st.caption("No upcoming fixtures.")
        return
    items = []
    for r in rows:
        items.append(
            f'<div class="match-row">'
            f'  <div class="match-left">'
            f'    <span class="match-date">{r["date"]}</span>'
            f'    <span class="venue-pill">{r["venue"]}</span>'
            f'    <span class="match-opp">{r["opponent"]}</span>'
            f'  </div>'
            f'</div>'
        )
    st.markdown(f'<div class="match-list">{"".join(items)}</div>', unsafe_allow_html=True)


def pie_chart_html(p_win, p_draw, p_loss, title, subtitle=""):
    w_pct = p_win * 100
    d_pct = p_draw * 100
    l_pct = p_loss * 100
    d_end = w_pct + d_pct

    sub_html = f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.7rem;color:#888;">{subtitle}</div>' if subtitle else ""

    return f"""
    <div style="
        border: 1px solid rgba(128,128,128,0.18);
        border-radius: 6px;
        padding: 18px 16px;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 10px;
        margin-bottom: 12px;
    ">
        <div style="text-align:center;line-height:1.35;">
            <div style="font-size:0.85rem;font-weight:500;">{title}</div>
            {sub_html}
        </div>
        <div style="
            width: 118px;
            height: 118px;
            border-radius: 50%;
            background: conic-gradient(
                #22c55e 0% {w_pct:.1f}%,
                #64748b {w_pct:.1f}% {d_end:.1f}%,
                #ef4444 {d_end:.1f}% 100%
            );
            display: flex;
            align-items: center;
            justify-content: center;
        ">
            <div style="
                width: 66px;
                height: 66px;
                border-radius: 50%;
                background: var(--background-color, #0e1117);
            "></div>
        </div>
        <div style="
            display: flex;
            gap: 14px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            color: #ccc;
        ">
            <span><span style="color:#22c55e;">●</span> W {w_pct:.0f}%</span>
            <span><span style="color:#64748b;">●</span> D {d_pct:.0f}%</span>
            <span><span style="color:#ef4444;">●</span> L {l_pct:.0f}%</span>
        </div>
    </div>
    """


page = st.segmented_control(
    "View",
    ["Standings", "Club", "Predictions"],
    default="Standings",
    label_visibility="collapsed",
)

if page == "Standings" or page is None:
    headers = [
        ("Pos", ""), ("Team", "left"), ("P", ""), ("W", ""), ("D", ""), ("L", ""),
        ("GF", ""), ("GA", ""), ("GD", ""), ("Pts", ""),
        ("GB", ""), ("Safe", ""), ("Title", ""), ("Surv", ""), ("Form", ""),
    ]
    head_html = "".join(f'<th class="{cls}">{h}</th>' for h, cls in headers)

    rows_html = ""
    for r in table:
        recent = last_five(done, r["team"]["id"])
        gd_val = r["goalDifference"]
        gd_str = f"+{gd_val}" if gd_val > 0 else str(gd_val)
        accent = zone_accent(r["position"])

        row_cells = [
            (r["position"], "muted"),
            (r["team"]["name"], "team-cell"),
            (r["playedGames"], ""),
            (r["won"], ""),
            (r["draw"], ""),
            (r["lost"], ""),
            (r["goalsFor"], "muted"),
            (r["goalsAgainst"], "muted"),
            (gd_str, ""),
            (r["points"], "pts-cell"),
            (points_behind_leader(r, table), "muted"),
            (points_above_safety(r, table), "muted"),
            (r["title"], "muted"),
            (r["survival"], "muted"),
            (form_html(recent), ""),
        ]
        cells_html = "".join(f'<td class="{cls}">{val}</td>' for val, cls in row_cells)
        rows_html += f'<tr style="border-left: 3px solid {accent} !important;">{cells_html}</tr>'

    st.markdown(
        f'<div class="epl-wrap"><table class="epl-table">'
        f'<thead><tr>{head_html}</tr></thead>'
        f'<tbody>{rows_html}</tbody></table></div>',
        unsafe_allow_html=True,
    )

    legend_items = "".join(
        f'<span class="legend-item"><span class="legend-bar" style="background:{color};"></span>{label}</span>'
        for _, color, label in ZONES
    )
    legend_items += (
        f'<span class="legend-item"><span class="legend-bar" style="background:{RELEGATION_COLOR};"></span>Relegation</span>'
    )
    st.markdown(f'<div class="legend">{legend_items}</div>', unsafe_allow_html=True)
    st.caption("Qualification spots are approximate and may shift with cup results.")

    if nxt:
        st.markdown(f'<div class="section-label">Next up · Matchday {nxt[0]["matchday"]}</div>', unsafe_allow_html=True)
        fixtures = [
            {"Date": m["utcDate"][:10],
             "Home": m["homeTeam"]["name"],
             "Away": m["awayTeam"]["name"]}
            for m in nxt
        ]
        render_table_html(fixtures)

elif page == "Club":
    chosen = st.selectbox("Club", sorted(team_ids), key="team_pick")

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
    c2.metric("Record", f"{wins}-{draws}-{losses}")
    c3.metric("Goals", f"{summary['gf']}-{summary['ga']}")
    c4.metric("Goal Diff", gd_text)

    st.caption(
        f"Home: {h['W']}W {h['D']}D {h['L']}L   ·   "
        f"Away: {a['W']}W {a['D']}D {a['L']}L"
    )

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown('<div class="section-label">Recent Results</div>', unsafe_allow_html=True)
        render_results_html(results[:8])
    with col_right:
        st.markdown('<div class="section-label">Upcoming</div>', unsafe_allow_html=True)
        render_upcoming_html(next_matches(all_matches, team_id, n=5))

    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.markdown('<div class="section-label">Players to Watch</div>', unsafe_allow_html=True)
        mine = watch_list(team_tlas[chosen])
        if mine is None:
            st.caption("Player data unavailable.")
        else:
            render_table_html(mine)
            st.caption(f"Minimum {min_minutes} minutes played.")

    with col_p2:
        upcoming = next_matches(all_matches, team_id, n=1)
        if upcoming:
            nxt_game = upcoming[0]
            opp_name = nxt_game["opponent"]
            date_text = nxt_game["date"]
            venue_text = "home" if nxt_game["venue"] == "H" else "away"
            st.markdown(
                f'<div class="section-label">Next Opponent · {opp_name} ({date_text}, {venue_text})</div>',
                unsafe_allow_html=True,
            )
            opp_players = watch_list(team_tlas[opp_name])
            if opp_players is None:
                st.caption("Player data unavailable.")
            else:
                render_table_html(opp_players)

    st.markdown('<div class="section-label">Team News</div>', unsafe_allow_html=True)
    news = news_list(team_tlas[chosen])
    if news is None:
        st.caption("Player data unavailable.")
    elif not news:
        st.caption("No injury or suspension news.")
    else:
        render_table_html(news)

elif page == "Predictions":
    st.caption("Experimental Elo-rating model. Not betting advice.")

    if model is None or ratings is None:
        st.caption("Prediction model unavailable.")
    else:
        pred_team = st.selectbox("Pick a team", sorted(team_ids), key="pred_pick")
        tid = team_ids[pred_team]
        pred_rows = next_matches(all_matches, tid, n=5)

        if not pred_rows:
            st.caption("No upcoming fixtures found for this team.")
        else:
            st.markdown(
                f'<div class="section-label">{pred_team} · Upcoming Win / Draw / Loss</div>',
                unsafe_allow_html=True,
            )
            cols = st.columns(min(len(pred_rows), 3))
            for idx, row in enumerate(pred_rows):
                opp_id = team_ids[row["opponent"]]
                if row["venue"] == "H":
                    p = fixture_probs(model, ratings, tid, opp_id)
                    win, lose = p["H"], p["A"]
                    venue = "Home"
                else:
                    p = fixture_probs(model, ratings, opp_id, tid)
                    win, lose = p["A"], p["H"]
                    venue = "Away"

                with cols[idx % len(cols)]:
                    st.markdown(
                        pie_chart_html(
                            win, p["D"], lose,
                            f"vs {row['opponent']}",
                            f"{row['date']} · {venue}",
                        ),
                        unsafe_allow_html=True,
                    )

        st.markdown('<div class="section-label">Elo Ratings</div>', unsafe_allow_html=True)
        ranked = sorted(table,
                        key=lambda r: ratings.get(r["team"]["id"], ELO_START),
                        reverse=True)
        elo_table = [
            {"Rank": i,
             "Team": r["team"]["name"],
             "Elo": round(ratings.get(r["team"]["id"], ELO_START)),
             "Pos": r["position"],
             "Pts": r["points"]}
            for i, r in enumerate(ranked, start=1)
        ]
        render_table_html(elo_table)
        st.caption(
            "Ratings start at 1500 and update across the last three seasons plus the current one. "
            "A 100-point gap implies ~64% expected score before home advantage."
        )

        with st.expander("Model evaluation"):
            st.write(
                "Tested on 110 finished matches of the 2026 season using pre-match data only "
                "(log loss, lower is better):"
            )
            st.write("- Base rate (no skill): `1.073`")
            st.write("- Logistic regression on Elo diff: `1.023`")