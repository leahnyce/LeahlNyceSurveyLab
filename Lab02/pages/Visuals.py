# pages/Visuals.py
# Music + Study Focus Visualizations (NO matplotlib)
# Reads data from data.csv and data.json

import streamlit as st
import pandas as pd
import json
import os

# PAGE CONFIGURATION
st.set_page_config(page_title="Visualizations", page_icon="📈")

st.title("Data Visualizations 📈")
st.write("Graphs based on the music + study focus survey data.")

st.divider()
st.header("Load Data")

# ---------------------------
# Robust file paths (works on Streamlit Cloud)
# This file lives in Lab02/pages/Visuals.py
# BASE_DIR becomes Lab02/
# ---------------------------
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data.csv")
JSON_PATH = os.path.join(BASE_DIR, "data.json")

# (Optional) show paths for debugging
with st.expander("Debug: file paths Streamlit is using"):
    st.write("CSV_PATH:", CSV_PATH)
    st.write("JSON_PATH:", JSON_PATH)

# ---------------------------
# Load CSV
# ---------------------------
csv_df = None
if os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 0:
    try:
        csv_df = pd.read_csv(CSV_PATH)
        st.success("Loaded data.csv successfully ✅")
        with st.expander("Preview data.csv"):
            st.dataframe(csv_df)
    except Exception as e:
        st.error(f"Could not read data.csv: {e}")
else:
    st.warning("data.csv is missing or empty. Go submit survey responses first!")

# ---------------------------
# Load JSON
# ---------------------------
json_data = {}
if os.path.exists(JSON_PATH) and os.path.getsize(JSON_PATH) > 0:
    try:
        with open(JSON_PATH, "r") as f:
            json_data = json.load(f)
        st.success("Loaded data.json successfully ✅")
        with st.expander("Preview data.json"):
            st.json(json_data)  #NEW
    except Exception as e:
        st.error(f"Could not read data.json: {e}")
else:
    st.warning("data.json is missing or empty. Fill it in for Part 1!")

st.divider()
st.header("Graphs")

if csv_df is None:
    st.stop()

# Ensure numeric columns are numeric
for col in ["minutes", "focus"]:
    if col in csv_df.columns:
        csv_df[col] = pd.to_numeric(csv_df[col], errors="coerce")

# Keep rows that have the columns we need
needed_cols = ["genre", "task", "minutes", "focus"]
missing = [c for c in needed_cols if c not in csv_df.columns]
if missing:
    st.error(f"Your CSV is missing these columns: {missing}")
    st.info("Make sure your data.csv has the header: genre,task,environment,music_on,minutes,focus,notes,timestamp")
    st.stop()

csv_df = csv_df.dropna(subset=needed_cols)

# ==========================================================
# GRAPH 1 (STATIC) - Bar chart: average focus by task (CSV)
# ==========================================================
st.subheader("Graph 1 (Static): Average Focus by Study Task")

avg_focus_by_task = (
    csv_df.groupby("task")["focus"]
    .mean()
    .sort_values(ascending=False)
)

st.bar_chart(avg_focus_by_task)
st.write("Static bar chart: the average focus rating for each task type.")

# ==========================================================
# GRAPH 2 (DYNAMIC) - Scatter: minutes vs focus (CSV)
# Inputs: genre multiselect + minutes range slider
# ==========================================================
st.subheader("Graph 2 (Dynamic): Focus vs Minutes (Filters)")

all_genres = sorted(csv_df["genre"].dropna().unique().tolist())
max_minutes = int(csv_df["minutes"].max()) if len(csv_df) > 0 else 240

# Session state defaults
if "g2_genres" not in st.session_state:
    st.session_state["g2_genres"] = all_genres
if "g2_min_range" not in st.session_state:
    st.session_state["g2_min_range"] = (0, max_minutes)

selected_genres = st.multiselect(  #NEW
    "Genres to include:",
    options=all_genres,
    default=st.session_state["g2_genres"]
)

min_range = st.slider(  #NEW
    "Minutes range:",
    min_value=0,
    max_value=max_minutes if max_minutes > 0 else 240,
    value=st.session_state["g2_min_range"]
)

update_g2 = st.button("Update Graph 2")  #NEW
if update_g2:
    st.session_state["g2_genres"] = selected_genres
    st.session_state["g2_min_range"] = min_range

g2_genres = st.session_state["g2_genres"]
lo, hi = st.session_state["g2_min_range"]

filtered_df = csv_df[
    (csv_df["genre"].isin(g2_genres)) &
    (csv_df["minutes"] >= lo) &
    (csv_df["minutes"] <= hi)
]

st.write("Dynamic scatter plot: filtered by selected genres + minutes range.")

if len(filtered_df) == 0:
    st.warning("No data matches your filters.")
else:
    st.scatter_chart(filtered_df, x="minutes", y="focus")  #NEW

# ==========================================================
# GRAPH 3 (DYNAMIC) - JSON Data Points (Line chart)
# Inputs: order + top N
# ==========================================================
st.subheader("Graph 3 (Dynamic): JSON Data Points")

chart_title = json_data.get("chart_title", "JSON Chart")
data_points = json_data.get("data_points", [])

if not isinstance(data_points, list) or len(data_points) == 0:
    st.error("Your data.json must include a list called 'data_points' with label/value pairs.")
    st.stop()

g3_df = pd.DataFrame(data_points)

if "label" not in g3_df.columns or "value" not in g3_df.columns:
    st.error("Each item in 'data_points' must have keys: 'label' and 'value'.")
    st.stop()

g3_df["value"] = pd.to_numeric(g3_df["value"], errors="coerce")
g3_df = g3_df.dropna(subset=["label", "value"])

if "g3_top_n" not in st.session_state:
    st.session_state["g3_top_n"] = min(3, len(g3_df))
if "g3_order" not in st.session_state:
    st.session_state["g3_order"] = "Highest"

order = st.selectbox(  #NEW
    "Show which values?",
    ["Highest", "Lowest"],
    index=["Highest", "Lowest"].index(st.session_state["g3_order"])
)

top_n = st.slider(  #NEW
    "How many items to show?",
    min_value=1,
    max_value=len(g3_df),
    value=st.session_state["g3_top_n"]
)

update_g3 = st.button("Update Graph 3")  #NEW
if update_g3:
    st.session_state["g3_order"] = order
    st.session_state["g3_top_n"] = top_n

g3_top_n = st.session_state["g3_top_n"]
g3_order = st.session_state["g3_order"]

ascending = (g3_order == "Lowest")

g3_plot = (
    g3_df.sort_values("value", ascending=ascending)
        .head(g3_top_n)
        .set_index("label")[["value"]]
)

st.write(f"**{chart_title}** — Built from `data.json` and updates with your inputs.")
st.line_chart(g3_plot)
