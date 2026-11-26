
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import joblib
import pickle

from pathlib import Path
from datetime import datetime


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="NYC MTA | Ridership Analytics",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
    }

    [data-testid="stSidebar"] {
        background-color: #151b26;
    }

    [data-testid="stMetric"] {
        background-color: #192333;
        border: 1px solid #26354a;
        padding: 18px;
        border-radius: 12px;
    }

    h1, h2, h3 {
        color: #f0f4fa;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #ffffff;
    }

    .sub-title {
        color: #9caec4;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 2. PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "NYC_MTA_Project_Outputs"


def locate_file(filename):
    locations = [
        BASE_DIR / filename,
        OUTPUT_DIR / filename
    ]

    for location in locations:
        if location.exists():
            return location

    return None


def load_csv(filename):
    path = locate_file(filename)

    if path is None:
        return None

    try:
        return pd.read_csv(path)
    except Exception as error:
        st.warning(f"Could not read {filename}: {error}")
        return None


# =========================================================
# 3. LOAD DATASET
# =========================================================

@st.cache_data
def load_dataset(path):
    data = pd.read_csv(path)

    if "month" in data.columns:
        data["month"] = data["month"].astype(str)

    return data


dataset_path = locate_file("fvdm-uavx.csv")

if dataset_path is None:
    st.error(
        "Dataset not found. Place fvdm-uavx.csv "
        "in the same folder as app.py."
    )
    st.stop()

df = load_dataset(str(dataset_path))


# =========================================================
# 4. LOAD MACHINE LEARNING MODEL
# =========================================================

@st.cache_resource
def load_model(path):
    errors = []

    try:
        return joblib.load(path), None
    except Exception as error:
        errors.append(f"Joblib: {error}")

    try:
        with open(path, "rb") as file:
            return pickle.load(file), None
    except Exception as error:
        errors.append(f"Pickle: {error}")

    return None, "\n".join(errors)


model_path = locate_file("random_forest_model.pkl")
model = None
model_error = None

if model_path is not None:
    model, model_error = load_model(str(model_path))
else:
    model_error = "random_forest_model.pkl was not found."


# =========================================================
# 5. LOAD EXPORTED PROJECT OUTPUTS
# =========================================================

project_summary = load_csv("project_summary.csv")
route_performance = load_csv("route_performance.csv")
route_clusters = load_csv("route_clusters.csv")
anomaly_results = load_csv("anomaly_results.csv")
model_predictions = load_csv("model_predictions.csv")
feature_importance = load_csv("feature_importance.csv")
model_comparison = load_csv("model_comparison.csv")
cluster_profile = load_csv("cluster_profile.csv")
route_anomalies = load_csv("route_anomalies.csv")


# =========================================================
# 6. HELPER FUNCTIONS
# =========================================================

def header(section, title, description):
    st.markdown(f"""
    <div class="sub-title">{section}</div>
    <div class="main-title">{title}</div>
    <div class="sub-title">{description}</div>
    """, unsafe_allow_html=True)

    st.divider()


def show_dataframe(data, title):
    if data is not None:
        st.subheader(title)
        st.dataframe(data, use_container_width=True, hide_index=True)
    else:
        st.info(f"{title} file is not available.")


def numeric_column(data, column):
    if data is not None and column in data.columns:
        return pd.to_numeric(data[column], errors="coerce")
    return pd.Series(dtype=float)


def get_options(column):
    if column not in df.columns:
        return []

    return sorted(
        df[column].dropna().unique().tolist(),
        key=str
    )


# =========================================================
# 7. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown("# 🚌 NYC MTA")
st.sidebar.caption("AI-powered Ridership Analytics")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Ridership Explorer",
        "AI Prediction",
        "Route Clusters",
        "Anomaly Detection",
        "Project Reports"
    ]
)

st.sidebar.divider()

st.sidebar.caption("PROJECT INFORMATION")
st.sidebar.write("Dataset: NYC MTA")
st.sidebar.write(f"Records: {len(df):,}")
st.sidebar.write(f"Routes: {df['route_id'].nunique() if 'route_id' in df.columns else 'N/A'}")
st.sidebar.write(f"Stops: {df['stop_id'].nunique() if 'stop_id' in df.columns else 'N/A'}")

st.sidebar.divider()
st.sidebar.caption("B.Tech CSE | AI/ML Semester Project")


# =========================================================
# 8. OVERVIEW DASHBOARD
# =========================================================

if page == "Overview":

    header(
        "DASHBOARD",
        "NYC MTA Ridership Analytics",
        "Data-driven analysis of bus stop ridership and transportation patterns."
    )

    total_records = len(df)

    total_routes = (
        df["route_id"].nunique()
        if "route_id" in df.columns else 0
    )

    total_stops = (
        df["stop_id"].nunique()
        if "stop_id" in df.columns else 0
    )

    avg_ridership = (
        pd.to_numeric(df["estimated_ridership"], errors="coerce").mean()
        if "estimated_ridership" in df.columns else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Dataset Records", f"{total_records:,}")
    c2.metric("Bus Routes", f"{total_routes:,}")
    c3.metric("Bus Stops", f"{total_stops:,}")
    c4.metric("Average Ridership", f"{avg_ridership:.2f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Ridership by Hour")

        if {"hour", "estimated_ridership"}.issubset(df.columns):
            hourly = (
                df.groupby("hour", as_index=False)["estimated_ridership"]
                .mean()
            )

            fig = px.line(
                hourly,
                x="hour",
                y="estimated_ridership",
                markers=True,
                template="plotly_dark",
                title="Average Estimated Ridership"
            )

            fig.update_layout(
                xaxis_title="Hour of Day",
                yaxis_title="Average Ridership"
            )

            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Top 10 Routes")

        if {"route_id", "estimated_ridership"}.issubset(df.columns):
            routes = (
                df.groupby("route_id")["estimated_ridership"]
                .sum()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                routes,
                x="route_id",
                y="estimated_ridership",
                template="plotly_dark",
                title="Total Estimated Ridership by Route"
            )

            st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True, hide_index=True)

    st.download_button(
        "Download Dataset",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="nyc_mta_dataset.csv",
        mime="text/csv"
    )


# =========================================================
# 9. RIDERSHIP EXPLORER
# =========================================================

elif page == "Ridership Explorer":

    header(
        "DATA ANALYTICS",
        "Ridership Explorer",
        "Explore ridership patterns using interactive filters."
    )

    filtered = df.copy()

    col1, col2, col3 = st.columns(3)

    if "route_id" in df.columns:
        with col1:
            selected_routes = st.multiselect(
                "Select Routes",
                get_options("route_id")
            )

            if selected_routes:
                filtered = filtered[
                    filtered["route_id"].isin(selected_routes)
                ]

    if "weekday" in df.columns:
        with col2:
            selected_days = st.multiselect(
                "Select Weekdays",
                get_options("weekday")
            )

            if selected_days:
                filtered = filtered[
                    filtered["weekday"].isin(selected_days)
                ]

    if "hour" in df.columns:
        with col3:
            selected_hours = st.multiselect(
                "Select Hours",
                get_options("hour")
            )

            if selected_hours:
                filtered = filtered[
                    filtered["hour"].isin(selected_hours)
                ]

    st.metric("Filtered Records", f"{len(filtered):,}")

    if "estimated_ridership" in filtered.columns:
        st.metric(
            "Average Estimated Ridership",
            f"{pd.to_numeric(filtered['estimated_ridership'], errors='coerce').mean():.2f}"
        )

    if {"hour", "estimated_ridership"}.issubset(filtered.columns):
        hourly = (
            filtered.groupby("hour", as_index=False)["estimated_ridership"]
            .mean()
        )

        fig = px.bar(
            hourly,
            x="hour",
            y="estimated_ridership",
            template="plotly_dark",
            title="Average Ridership by Hour"
        )

        st.plotly_chart(fig, use_container_width=True)

    if {"weekday", "estimated_ridership"}.issubset(filtered.columns):
        daily = (
            filtered.groupby("weekday", as_index=False)["estimated_ridership"]
            .mean()
        )

        fig = px.bar(
            daily,
            x="weekday",
            y="estimated_ridership",
            template="plotly_dark",
            title="Average Ridership by Weekday"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Filtered Dataset")
    st.dataframe(filtered, use_container_width=True, hide_index=True)

    st.download_button(
        "Export Filtered Data",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_ridership.csv",
        mime="text/csv"
    )


# =========================================================
# 10. AI RIDERSHIP PREDICTION
# =========================================================

elif page == "AI Prediction":

    header(
        "MACHINE LEARNING",
        "Ridership Prediction",
        "Use the saved Random Forest pipeline to estimate stop-level ridership."
    )

    if model is None:
        st.error("Random Forest model could not be loaded.")
        st.code(model_error or "Unknown loading error")
        st.info(
            "Check that random_forest_model.pkl is in your project "
            "root or NYC_MTA_Project_Outputs folder."
        )
        st.stop()

    required_features = [
        "hour",
        "stop_sequence",
        "weekday",
        "day_type",
        "route_id",
        "trip_type",
        "stop_id",
        "direction_id"
    ]

    missing_features = [
        feature for feature in required_features
        if feature not in df.columns
    ]

    if missing_features:
        st.error(f"Missing model input columns: {missing_features}")
        st.stop()

    st.success("Random Forest model loaded successfully.")

    st.caption(
        "Choose a combination of inputs from the available dataset categories."
    )

    left, right = st.columns(2)

    with left:
        selected_hour = st.selectbox(
            "Hour of Day",
            get_options("hour")
        )

        selected_weekday = st.selectbox(
            "Weekday",
            get_options("weekday")
        )

        selected_route = st.selectbox(
            "Bus Route",
            get_options("route_id")
        )

        route_data = df[df["route_id"] == selected_route]

        selected_stop = st.selectbox(
            "Bus Stop",
            sorted(route_data["stop_id"].dropna().unique().tolist(), key=str)
        )

    with right:
        selected_day_type = st.selectbox(
            "Day Type",
            get_options("day_type")
        )

        selected_trip_type = st.selectbox(
            "Trip Type",
            get_options("trip_type")
        )

        selected_direction = st.selectbox(
            "Direction",
            get_options("direction_id")
        )

        stop_data = route_data[
            route_data["stop_id"] == selected_stop
        ]

        valid_sequences = sorted(
            stop_data["stop_sequence"].dropna().unique().tolist()
        )

        if valid_sequences:
            selected_sequence = st.selectbox(
                "Stop Sequence",
                valid_sequences
            )
        else:
            st.warning("No stop sequence found for this route and stop.")
            selected_sequence = st.number_input(
                "Stop Sequence",
                min_value=0,
                value=1
            )

    input_data = pd.DataFrame([{
        "hour": selected_hour,
        "stop_sequence": selected_sequence,
        "weekday": selected_weekday,
        "day_type": selected_day_type,
        "route_id": selected_route,
        "trip_type": selected_trip_type,
        "stop_id": selected_stop,
        "direction_id": selected_direction
    }], columns=required_features)

    st.divider()

    if st.button("Predict Ridership", type="primary", use_container_width=True):

        try:
            prediction = float(model.predict(input_data)[0])
            prediction = max(0, prediction)

            st.session_state.setdefault("prediction_history", [])

            st.success("Prediction completed successfully!")

            st.metric(
                "Estimated Stop-Level Ridership",
                f"{prediction:.2f}"
            )

            record = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                **input_data.iloc[0].to_dict(),
                "predicted_ridership": prediction
            }

            st.session_state.prediction_history.append(record)

            st.info(
                "This is a model estimate based on the selected features, "
                "not a live passenger count or actual bus occupancy."
            )

        except Exception as error:
            st.error(f"Prediction failed: {error}")

    st.divider()

    st.subheader("Prediction History")

    history = st.session_state.get("prediction_history", [])

    if history:
        history_df = pd.DataFrame(history)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Prediction History",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="prediction_history.csv",
            mime="text/csv"
        )

        if st.button("Clear Prediction History"):
            st.session_state.prediction_history = []
            st.rerun()

    else:
        st.info("No predictions have been saved in this session yet.")


# =========================================================
# 11. ROUTE CLUSTERING
# =========================================================

elif page == "Route Clusters":

    header(
        "UNSUPERVISED LEARNING",
        "Route Clustering",
        "Explore bus route groups generated using K-Means clustering."
    )

    if route_clusters is not None:

        st.metric(
            "Routes Clustered",
            f"{len(route_clusters):,}"
        )

        if "cluster" in route_clusters.columns:

            cluster_counts = (
                route_clusters["cluster"]
                .value_counts()
                .sort_index()
                .reset_index()
            )

            cluster_counts.columns = ["Cluster", "Routes"]

            fig = px.bar(
                cluster_counts,
                x="Cluster",
                y="Routes",
                color="Cluster",
                template="plotly_dark",
                title="Route Distribution Across Clusters"
            )

            st.plotly_chart(fig, use_container_width=True)

        show_dataframe(route_clusters, "Route Cluster Assignments")

    else:
        st.warning("route_clusters.csv was not found.")

    show_dataframe(cluster_profile, "Cluster Profiles")


# =========================================================
# 12. ANOMALY DETECTION
# =========================================================

elif page == "Anomaly Detection":

    header(
        "ANOMALY DETECTION",
        "Unusual Ridership Patterns",
        "Explore records flagged by the Isolation Forest algorithm."
    )

    if anomaly_results is not None:

        st.metric(
            "Records Analyzed",
            f"{len(anomaly_results):,}"
        )

        if "anomaly" in anomaly_results.columns:

            anomaly_counts = (
                anomaly_results["anomaly"]
                .value_counts()
                .reset_index()
            )

            anomaly_counts.columns = ["Category", "Records"]

            fig = px.pie(
                anomaly_counts,
                names="Category",
                values="Records",
                hole=0.55,
                template="plotly_dark",
                title="Normal Records vs Anomaly Flags"
            )

            st.plotly_chart(fig, use_container_width=True)

        show_dataframe(anomaly_results.head(1000), "Anomaly Results (First 1,000 Rows)")

    else:
        st.warning("anomaly_results.csv was not found.")

    show_dataframe(route_anomalies, "Route-Level Anomaly Summary")

    st.caption(
        "Anomaly flags indicate statistically unusual patterns. "
        "They do not independently establish operational problems."
    )


# =========================================================
# 13. PROJECT REPORTS
# =========================================================

elif page == "Project Reports":

    header(
        "PROJECT OUTPUTS",
        "Reports & Model Performance",
        "Review exported machine learning and data analysis results."
    )

    st.subheader("Model Comparison")
    show_dataframe(model_comparison, "Model Evaluation Metrics")

    st.subheader("Feature Importance")
    show_dataframe(feature_importance, "Random Forest Feature Importance")

    if feature_importance is not None:

        importance_column = next(
            (
                column for column in feature_importance.columns
                if "importance" in column.lower()
            ),
            None
        )

        name_column = next(
            (
                column for column in feature_importance.columns
                if column != importance_column
            ),
            None
        )

        if importance_column and name_column:

            importance_data = feature_importance.nlargest(
                15, importance_column
            )

            fig = px.bar(
                importance_data,
                x=importance_column,
                y=name_column,
                orientation="h",
                template="plotly_dark",
                title="Top 15 Important Features"
            )

            fig.update_layout(yaxis={"categoryorder": "total ascending"})

            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Project Summary")
    show_dataframe(project_summary, "Summary Statistics")

    st.subheader("Route Performance")
    show_dataframe(route_performance, "Route Performance Report")

    st.subheader("Model Predictions")
    show_dataframe(
        model_predictions.head(1000) if model_predictions is not None else None,
        "Model Predictions (First 1,000 Rows)"
    )


# =========================================================
# 14. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("NYC MTA RIDERSHIP ANALYTICS")
st.sidebar.caption("AI/ML Semester Project")
