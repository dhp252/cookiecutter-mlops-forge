"""Streamlit dashboard for monitoring model performance."""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import mlflow
from mlflow.tracking import MlflowClient
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime, timedelta


# Set page config
st.set_page_config(
    page_title="{{ cookiecutter.project_name }} Dashboard",
    page_icon="📊",
    layout="wide",
)

# Initialize MLflow client
tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
mlflow.set_tracking_uri(tracking_uri)
client = MlflowClient()
experiment_name = "{{ cookiecutter.project_slug }}_experiment"

try:
    experiment = client.get_experiment_by_name(experiment_name)
    experiment_id = experiment.experiment_id
except:
    st.error(f"Experiment {experiment_name} not found. Please create it first.")
    experiment_id = None


# Title
st.title("{{ cookiecutter.project_name }} Dashboard")

# Sidebar
st.sidebar.header("Settings")
date_range = st.sidebar.slider(
    "Date Range (days)",
    min_value=1,
    max_value=30,
    value=7,
)

# Main content
st.header("Model Performance")

# Only proceed if we have an experiment
if experiment_id:
    # Get runs
    runs = client.search_runs(
        experiment_ids=[experiment_id],
        filter_string="",
        max_results=100,
        order_by=["start_time DESC"],
    )

    if runs:
        # Convert runs to DataFrame
        runs_data = []
        for run in runs:
            run_data = {
                "run_id": run.info.run_id,
                "start_time": pd.to_datetime(run.info.start_time, unit="ms"),
                "status": run.info.status,
            }

            # Add metrics
            for key, value in run.data.metrics.items():
                run_data[key] = value

            # Add parameters
            for key, value in run.data.params.items():
                run_data[f"param_{key}"] = value

            runs_data.append(run_data)

        runs_df = pd.DataFrame(runs_data)

        # Filter by date range
        date_cutoff = datetime.now() - timedelta(days=date_range)
        filtered_runs = runs_df[runs_df["start_time"] >= date_cutoff]

        # Display metrics over time
        st.subheader("Metrics Over Time")
        metrics_cols = [col for col in runs_df.columns
                       if col not in ["run_id", "start_time", "status"]
                       and not col.startswith("param_")]

        selected_metrics = st.multiselect(
            "Select metrics to display",
            options=metrics_cols,
            default=["rmse", "r2"] if "rmse" in metrics_cols and "r2" in metrics_cols else metrics_cols[:2] if len(metrics_cols) >= 2 else metrics_cols
        )

        if selected_metrics:
            # Plot metrics over time
            fig = px.line(
                filtered_runs.sort_values("start_time"),
                x="start_time",
                y=selected_metrics,
                title="Model Metrics Over Time",
                markers=True,
            )
            st.plotly_chart(fig, use_container_width=True)

            # Create a table with the latest runs
            st.subheader("Latest Runs")
            latest_runs = runs_df[["start_time", "status"] + list(selected_metrics)].head(10)
            st.dataframe(latest_runs)

            # Best model
            st.subheader("Best Model")

            # Determine the primary metric for sorting (default to first selected metric)
            primary_metric = st.selectbox(
                "Select primary metric for determining best model",
                options=selected_metrics,
                index=0
            )

            # Determine sort order (lower is better for errors, higher is better for scores)
            lower_better = st.checkbox(
                "Lower is better for this metric",
                value=True if primary_metric.lower() in ["rmse", "mse", "mae", "error"] else False
            )

            # Sort based on the primary metric
            if lower_better:
                best_run = runs_df.loc[runs_df[primary_metric].idxmin()]
            else:
                best_run = runs_df.loc[runs_df[primary_metric].idxmax()]

            # Display best run info
            st.markdown(f"**Best run ID:** {best_run['run_id']}")
            st.markdown(f"**Run date:** {best_run['start_time']}")

            # Display metrics for best run
            metrics_df = pd.DataFrame({
                "Metric": selected_metrics,
                "Value": [best_run[metric] for metric in selected_metrics]
            })
            st.dataframe(metrics_df)

            # Parameter importance
            st.subheader("Parameter Importance")

            # Get parameter columns
            param_cols = [col for col in runs_df.columns if col.startswith("param_")]

            if param_cols:
                # Create scatter plots for each parameter vs. the primary metric
                for param in param_cols:
                    param_name = param.replace("param_", "")

                    # Check if parameter has numerical values
                    if pd.to_numeric(runs_df[param], errors='coerce').notna().all():
                        runs_df[param] = pd.to_numeric(runs_df[param])
                        fig = px.scatter(
                            runs_df,
                            x=param,
                            y=primary_metric,
                            title=f"{param_name} vs {primary_metric}",
                            trendline="ols"
                        )
                        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No runs found for this experiment.")
else:
    st.info("Please select or create an experiment to view model performance metrics.")

# Add data exploration section
st.header("Data Exploration")
st.info("Upload a dataset to explore or use a sample dataset.")

uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
if uploaded_file is not None:
    # Read data
    df = pd.read_csv(uploaded_file)

    # Show data summary
    st.subheader("Data Summary")
    st.write(f"Shape: {df.shape}")
    st.dataframe(df.head())

    # Show descriptive statistics
    st.subheader("Descriptive Statistics")
    st.dataframe(df.describe())

    # Data visualization
    st.subheader("Data Visualization")

    # Select columns for visualization
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    if numeric_cols:
        x_col = st.selectbox("Select X axis", options=numeric_cols)
        y_col = st.selectbox("Select Y axis", options=numeric_cols, index=min(1, len(numeric_cols)-1))

        # Scatter plot
        fig = px.scatter(df, x=x_col, y=y_col, title=f"{x_col} vs {y_col}")
        st.plotly_chart(fig, use_container_width=True)

        # Correlation heatmap
        st.subheader("Correlation Matrix")
        corr = df[numeric_cols].corr()
        fig = px.imshow(corr, text_auto=True, aspect="auto")
        st.plotly_chart(fig, use_container_width=True)
