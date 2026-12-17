import streamlit as st
import pandas as pd
import altair as alt
from stats import (
    calculate_hitting_percentage,
    calculate_pass_rating,
    calculate_serve_stats,
    calculate_rotation_stats,
)

DATA_PATH = "data/sample_match.csv"

st.set_page_config(page_title="CourtMetric", page_icon="🏐", layout="wide")
st.title("🏐 CourtMetric")
st.caption("Courtside Volleyball Event Logger & Analytics")

def load_data():
    return pd.read_csv(DATA_PATH)

def save_data(df):
    df.to_csv(DATA_PATH, index=False)

def parse_shortcut(code):
    """Parses shorthand like '12ak' (Player 12, Attack, Kill) or '4p3' (Player 4, Pass, 3)."""
    code = code.strip().lower()
    if len(code) < 3:
        return None
    action_char = code[-2]
    grade_char = code[-1]
    player_str = code[:-2]

    if not player_str.isdigit():
        return None

    action_map = {"a": "Attack", "s": "Serve", "p": "Pass"}
    grade_map = {
        "Attack": {"k": "Kill", "e": "Error", "i": "In_Play"},
        "Serve": {"a": "Ace", "e": "Error", "i": "In_Play"},
        "Pass": {"0": "0", "1": "1", "2": "2", "3": "3"},
    }

    action = action_map.get(action_char)
    if not action:
        return None
    grade = grade_map[action].get(grade_char)
    if not grade:
        return None

    return int(player_str), action, grade

# --- SIDEBAR: MULTI-MATCH SELECTOR ---
full_df = load_data()
match_options = ["All Matches"] + sorted(full_df["match_id"].dropna().unique().tolist())
selected_match = st.sidebar.selectbox("Filter by Match", options=match_options)

if selected_match == "All Matches":
    df = full_df.copy()
else:
    df = full_df[full_df["match_id"] == selected_match].copy()

st.sidebar.caption(f"Showing **{len(df)}** logged events")

# Create two tabs
tab_dashboard, tab_logger = st.tabs(["📊 Post-Match Dashboard", "⚡ Courtside Logger"])

# --- TAB 1: DASHBOARD ---
with tab_dashboard:
    hitting_df = calculate_hitting_percentage(df)
    passing_df = calculate_pass_rating(df)
    serve_df = calculate_serve_stats(df)
    rot_df = calculate_rotation_stats(df)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("Attack Efficiency")
        st.dataframe(hitting_df, width="stretch", hide_index=True)
    with col2:
        st.subheader("Serve-Receive (0–3)")
        st.dataframe(passing_df, width="stretch", hide_index=True)
    with col3:
        st.subheader("Serving Efficiency")
        st.dataframe(serve_df, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Visual Breakdowns")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.caption("Hitting % by Player")
        hitting_chart = (
            alt.Chart(hitting_df)
            .mark_bar(size=28, color="#60A5FA")
            .encode(
                x=alt.X("Player:N", title="Player #", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Hitting %:Q", scale=alt.Scale(domain=[-1.0, 1.0]), title="Hitting %"),
                tooltip=["Player", "Kills", "Errors", "Attempts", "Hitting %"],
            )
            .properties(height=300)
        )
        st.altair_chart(hitting_chart, width="stretch")

    with chart_col2:
        st.caption("Rotation Performance (Side-by-Side)")
        rot_long = rot_df.melt(
            id_vars="Rotation",
            value_vars=["Points Won (K+A)", "Errors"],
            var_name="Metric",
            value_name="Count",
        )
        rot_chart = (
            alt.Chart(rot_long)
            .mark_bar(size=22)
            .encode(
                x=alt.X("Rotation:N", title="Rotation", axis=alt.Axis(labelAngle=0)),
                xOffset="Metric:N",
                y=alt.Y("Count:Q", title="Events"),
                color=alt.Color(
                    "Metric:N",
                    scale=alt.Scale(
                        domain=["Points Won (K+A)", "Errors"],
                        range=["#2563EB", "#93C5FD"],
                    ),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=["Rotation", "Metric", "Count"],
            )
            .properties(height=300)
        )
        st.altair_chart(rot_chart, width="stretch")

    with st.expander("View Raw Match Log"):
        st.dataframe(df, width="stretch")

# --- TAB 2: COURTSIDE LOGGER ---
with tab_logger:
    st.subheader("⚡ Fast Keyboard Shortcut Logger")
    st.caption("Type **`[Player][Action][Result]`** and hit Enter — e.g. `12ak` (Kill), `7sa` (Ace), `4p3` (Pass 3), `12ae` (Attack Error)")

    c_match, c_set, c_rot = st.columns(3)
    with c_match:
        match_id = st.text_input("Match ID", value="2026-12-12_vs_Lund")
    with c_set:
        set_number = st.number_input("Set", min_value=1, max_value=5, value=1)
    with c_rot:
        rotation = st.selectbox("Rotation", options=[1, 2, 3, 4, 5, 6])

    with st.form("shortcut_form", clear_on_submit=True):
        shortcut = st.text_input("Shortcut Code", placeholder="e.g. 12ak")
        shortcut_submit = st.form_submit_button("Log Shortcut (Enter)", type="primary", width="stretch")

        if shortcut_submit:
            parsed = parse_shortcut(shortcut)
            if parsed is None:
                st.error("Invalid code. Use format like `12ak` (a=Attack, s=Serve, p=Pass | k/e/i/a/0-3).")
            else:
                p_num, act, grd = parsed
                current_df = load_data()
                new_row = pd.DataFrame([{
                    "match_id": match_id,
                    "set_number": int(set_number),
                    "rotation": int(rotation),
                    "player_number": p_num,
                    "action": act,
                    "grade": grd,
                }])
                save_data(pd.concat([current_df, new_row], ignore_index=True))
                st.success(f"Logged: #{p_num} — {act} ({grd})")

    st.divider()
    with st.expander("Use Dropdown Form Instead"):
        action = st.selectbox("Action", options=["Attack", "Pass", "Serve"])
        if action == "Attack":
            grade_options = ["Kill", "Error", "In_Play"]
        elif action == "Serve":
            grade_options = ["Ace", "Error", "In_Play"]
        else:
            grade_options = ["3", "2", "1", "0"]

        with st.form("event_form", clear_on_submit=False):
            player_number = st.number_input("Player #", min_value=1, max_value=99, value=12)
            grade = st.selectbox("Grade / Result", options=grade_options)
            if st.form_submit_button("Log Event", width="stretch"):
                current_df = load_data()
                new_row = pd.DataFrame([{
                    "match_id": match_id,
                    "set_number": int(set_number),
                    "rotation": int(rotation),
                    "player_number": int(player_number),
                    "action": action,
                    "grade": grade,
                }])
                save_data(pd.concat([current_df, new_row], ignore_index=True))
                st.success(f"Logged: #{player_number} — {action} ({grade})")

    if st.button("↩️ Undo Last Entry"):
        current_df = load_data()
        if len(current_df) > 0:
            save_data(current_df.iloc[:-1])
            st.warning("Removed the last logged event.")
        else:
            st.info("No events left to undo.")

    st.caption("Most Recent 5 Events")
    st.dataframe(load_data().tail(5), width="stretch", hide_index=True)