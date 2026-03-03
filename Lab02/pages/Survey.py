# This creates the page for users to input data.
# The collected data should be appended to the 'data.csv' file.

import streamlit as st
import pandas as pd
import os  # file system operations (check if file exists)

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Survey",
    page_icon="📝",
)

# PAGE TITLE AND USER DIRECTIONS
st.title("Music + Study Focus Survey 🎧📚")
st.write("Please answer these questions to add your responses to the dataset.")

with st.expander("What are we collecting?"):
    st.markdown(
        """
        **We save one row per person with:**
        - **genre** (text)
        - **task** (what you were studying)
        - **environment** (where you studied)
        - **minutes** (how long you studied)
        - **focus** (1–10 rating)
        - **music_on** (Yes/No)
        - **notes** (optional)
        - **timestamp** (auto)
        """
    )

# DATA INPUT FORM
with st.form("survey_form"):
    st.subheader("Your study session")

    genre = st.text_input("What genre did you listen to? (ex: pop, rap, classical, jazz)")

    task = st.selectbox(
        "What were you studying?",
        ["Homework", "Coding", "Reading", "Math/Problem Sets", "Exam Prep", "Other"]
    )

    environment = st.selectbox(
        "Where were you studying?",
        ["Dorm/Apartment", "Library", "Cafe", "Lecture/Studio Space", "Outside", "Other"]
    )

    music_on = st.radio("Was music actually playing?", ["Yes", "No"], horizontal=True)

    minutes = st.slider(
        "How long did you study? (minutes)",
        min_value=0, max_value=240, value=45, step=5
    )

    focus = st.slider(
        "How focused did you feel? (1 = not focused, 10 = locked in)",
        min_value=1, max_value=10, value=7
    )

    notes = st.text_input("Optional: artist/playlist or any notes (short)")

    submitted = st.form_submit_button("Submit Data")

    if submitted:
        # Validation
        if genre.strip() == "":
            st.error("Please enter a genre (at least 1 word).")
            st.stop()

        # Create a new row
        new_row = pd.DataFrame([{
            "genre": genre.strip(),
            "task": task,
            "environment": environment,
            "music_on": music_on,
            "minutes": minutes,
            "focus": focus,
            "notes": notes.strip(),
            "timestamp": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        }])

        # Append to CSV (write header only if file doesn't exist yet)
        file_exists = os.path.exists("data.csv")
        new_row.to_csv("data.csv", mode="a", header=not file_exists, index=False)

        st.success("Saved! Your response was added to data.csv 🎉")
        st.write("**Preview of what you submitted:**")
        st.dataframe(new_row)

# DATA DISPLAY (debug)
st.divider()
st.header("Current Data in CSV")

if os.path.exists("data.csv") and os.path.getsize("data.csv") > 0:
    current_data_df = pd.read_csv("data.csv")
    st.dataframe(current_data_df)
else:
    st.warning("The 'data.csv' file is empty or does not exist yet.")
