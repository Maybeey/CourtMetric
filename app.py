import streamlit as st
import pandas as pd
from stats import (
    calculate_hitting_percentage,
    calculate_pass_rating,
    calculate_serve_stats,
)

DATA_PATH = "data/sample_match.csv"

st.set_page_config(page_title="CourtMetric", page_icon="🏐", layout="wide")
st.title("🏐 CourtMetric")
st.caption("Courtside Volleyball Event Logger & Analytics")

# Helper functions to read/write the CSV
def load_data():
    return pd.read_csv(DATA_PATH)

def save_data(df):
    df.to_csv(DATA_PATH, index=False)

# Create two tabs
tab_dashboard, tab_logger = st.tabs(["📊 Post-Match Dashboard", "⚡ Courtside Logger"])

# --- TAB 1: DASHBOARD ---
with tab_dashboard:
    df = load_data()

    hitting_df = calculate_hitting_percentage(df)
    passing_df = calculate_pass_rating(df)
    serve_df = calculate_serve_stats(df)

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

    with st.expander("View Raw Match Log"):
        st.dataframe(df, width="stretch")

# --- TAB 2: COURTSIDE LOGGER ---
with tab_logger:
    st.subheader("Log a Live Rally Event")

    # Moving Action outside the form lets the Grade dropdown update immediately
    action = st.selectbox("Action", options=["Attack", "Pass", "Serve"])

    if action == "Attack":
        grade_options = ["Kill", "Error", "In_Play"]
    elif action == "Serve":
        grade_options = ["Ace", "Error", "In_Play"]
    else:  # Pass
        grade_options = ["3", "2", "1", "0"]

    with st.form("event_form", clear_on_submit=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            match_id = st.text_input("Match ID", value="2026-12-12_vs_Lund")
            set_number = st.number_input("Set", min_value=1, max_value=5, value=1)
        with c2:
            rotation = st.selectbox("Rotation", options=[1, 2, 3, 4, 5, 6])
            player_number = st.number_input("Player #", min_value=1, max_value=99, value=12)
        with c3:
            st.write(f"**Selected Action:** {action}")
            grade = st.selectbox("Grade / Result", options=grade_options)

        submitted = st.form_submit_button("Log Event", type="primary", width="stretch")

        if submitted:
            df = load_data()
            new_row = pd.DataFrame([{
                "match_id": match_id,
                "set_number": int(set_number),
                "rotation": int(rotation),
                "player_number": int(player_number),
                "action": action,
                "grade": grade,
            }])
            df = pd.concat([df, new_row], ignore_index=True)
            save_data(df)
            st.success(f"Logged: #{player_number} — {action} ({grade})")

    # Undo button to remove the most recent entry
    if st.button("↩️ Undo Last Entry"):
        df = load_data()
        if len(df) > 0:
            df = df.iloc[:-1]  # Drop the very last row
            save_data(df)
            st.warning("Removed the last logged event.")
        else:
            st.info("No events left to undo.")

    st.caption("Most Recent 5 Events")
    st.dataframe(load_data().tail(5), width="stretch", hide_index=True)