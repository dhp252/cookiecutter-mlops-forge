"""Gradio dashboard for monitoring model performance."""

import gradio as gr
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


def setup_mlflow():
    """Setup MLflow client and return experiment."""
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient()
    experiment_name = "{{ cookiecutter.project_slug }}_experiment"

    try:
        experiment = client.get_experiment_by_name(experiment_name)
        experiment_id = experiment.experiment_id
        return client, experiment_id
    except:
        return client, None


def get_run_data(client, experiment_id, date_range):
    """Get MLflow run data."""
    if not experiment_id:
        return pd.DataFrame(), pd.DataFrame()

    date_cutoff = datetime.now() - timedelta(days=date_range)

    # Get runs
    runs = client.search_runs(
        experiment_ids=[experiment_id],
        filter_string="",
        max_results=100,
        order_by=["start_time DESC"],
    )

    if not runs:
        return pd.DataFrame(), pd.DataFrame()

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
    filtered_runs = runs_df[runs_df["start_time"] >= date_cutoff]

    return runs_df, filtered_runs


def plot_metrics_over_time(filtered_runs, selected_metrics):
    """Plot metrics over time."""
    if filtered_runs.empty or not selected_metrics:
        return None

    fig = px.line(
        filtered_runs.sort_values("start_time"),
        x="start_time",
        y=selected_metrics,
        title="Model Metrics Over Time",
        markers=True,
    )
    return fig


def get_best_run(runs_df, metric, lower_is_better):
    """Get the best run based on the metric."""
    if runs_df.empty or metric not in runs_df.columns:
        return None

    if lower_is_better:
        best_run = runs_df.loc[runs_df[metric].idxmin()]
    else:
        best_run = runs_df.loc[runs_df[metric].idxmax()]

    return best_run


def parameter_importance_plot(runs_df, param, metric):
    """Create scatter plot for parameter importance."""
    if runs_df.empty or param not in runs_df.columns or metric not in runs_df.columns:
        return None

    # Check if parameter has numerical values
    if pd.to_numeric(runs_df[param], errors='coerce').notna().all():
        runs_df[param] = pd.to_numeric(runs_df[param])
        fig = px.scatter(
            runs_df,
            x=param,
            y=metric,
            title=f"{param.replace('param_', '')} vs {metric}",
            trendline="ols"
        )
        return fig
    return None


def create_correlation_heatmap(df):
    """Create correlation heatmap."""
    if df.empty:
        return None

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return None

    corr = df[numeric_cols].corr()
    fig = px.imshow(corr, text_auto=True, aspect="auto")
    return fig


def create_scatter_plot(df, x_col, y_col):
    """Create scatter plot."""
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return None

    fig = px.scatter(df, x=x_col, y=y_col, title=f"{x_col} vs {y_col}")
    return fig


def model_performance_tab():
    """Create model performance tab UI."""
    client, experiment_id = setup_mlflow()

    with gr.Blocks() as model_tab:
        with gr.Row():
            gr.Markdown("## Model Performance")

        with gr.Row():
            date_range_slider = gr.Slider(
                minimum=1, maximum=30, value=7, step=1,
                label="Date Range (days)"
            )
            refresh_button = gr.Button("Refresh Data")

        metrics_plot = gr.Plot(label="Metrics Over Time")

        with gr.Row():
            available_metrics = gr.Dropdown(
                multiselect=True,
                label="Select Metrics to Display",
                interactive=True
            )

        with gr.Row():
            gr.Markdown("### Latest Runs")
            latest_runs_table = gr.DataFrame()

        with gr.Row():
            gr.Markdown("### Best Model")

        with gr.Row():
            best_metric_dropdown = gr.Dropdown(label="Select Primary Metric")
            lower_better_checkbox = gr.Checkbox(
                value=True,
                label="Lower is Better for this Metric"
            )

        best_run_info = gr.Markdown()
        best_run_metrics = gr.DataFrame()

        with gr.Row():
            gr.Markdown("### Parameter Importance")

        param_importance_plots = gr.Plot()
        param_selector = gr.Dropdown(label="Select Parameter")

        def update_data(date_range):
            runs_df, filtered_runs = get_run_data(client, experiment_id, date_range)

            if runs_df.empty:
                return (
                    [],
                    None,
                    pd.DataFrame(),
                    [],
                    "",
                    pd.DataFrame(),
                    []
                )

            # Get available metrics and parameters
            metrics = [col for col in runs_df.columns
                      if col not in ["run_id", "start_time", "status"]
                      and not col.startswith("param_")]

            params = [col for col in runs_df.columns if col.startswith("param_")]

            # Default selections
            default_metrics = ["rmse", "r2"] if "rmse" in metrics and "r2" in metrics else metrics[:2] if len(metrics) >= 2 else metrics

            # Latest runs table
            latest = runs_df[["start_time", "status"] + metrics].head(10)

            return metrics, None, latest, metrics, "", pd.DataFrame(), params

        def update_plot(filtered_date_range, selected_metrics):
            _, filtered_runs = get_run_data(client, experiment_id, filtered_date_range)
            plot = plot_metrics_over_time(filtered_runs, selected_metrics)
            return plot

        def update_best_run(date_range, primary_metric, lower_is_better):
            runs_df, _ = get_run_data(client, experiment_id, date_range)

            if runs_df.empty or primary_metric not in runs_df.columns:
                return "", pd.DataFrame()

            best_run = get_best_run(runs_df, primary_metric, lower_is_better)

            if best_run is None:
                return "", pd.DataFrame()

            metrics = [col for col in runs_df.columns
                      if col not in ["run_id", "start_time", "status"]
                      and not col.startswith("param_")]

            # Create markdown for best run info
            run_info = f"**Best run ID:** {best_run['run_id']}\n\n**Run date:** {best_run['start_time']}"

            # Create metrics dataframe
            metrics_df = pd.DataFrame({
                "Metric": metrics,
                "Value": [best_run[metric] for metric in metrics]
            })

            return run_info, metrics_df

        def update_param_plot(date_range, parameter, primary_metric, lower_is_better):
            runs_df, _ = get_run_data(client, experiment_id, date_range)

            if runs_df.empty:
                return None

            plot = parameter_importance_plot(runs_df, parameter, primary_metric)
            return plot

        # Set up event handlers
        refresh_button.click(
            update_data,
            inputs=[date_range_slider],
            outputs=[
                available_metrics,
                metrics_plot,
                latest_runs_table,
                best_metric_dropdown,
                best_run_info,
                best_run_metrics,
                param_selector
            ]
        )

        available_metrics.change(
            update_plot,
            inputs=[date_range_slider, available_metrics],
            outputs=[metrics_plot]
        )

        best_metric_dropdown.change(
            update_best_run,
            inputs=[date_range_slider, best_metric_dropdown, lower_better_checkbox],
            outputs=[best_run_info, best_run_metrics]
        )

        lower_better_checkbox.change(
            update_best_run,
            inputs=[date_range_slider, best_metric_dropdown, lower_better_checkbox],
            outputs=[best_run_info, best_run_metrics]
        )

        param_selector.change(
            update_param_plot,
            inputs=[date_range_slider, param_selector, best_metric_dropdown, lower_better_checkbox],
            outputs=[param_importance_plots]
        )

        # Initialize the UI
        refresh_button.click(
            update_data,
            inputs=[date_range_slider],
            outputs=[
                available_metrics,
                metrics_plot,
                latest_runs_table,
                best_metric_dropdown,
                best_run_info,
                best_run_metrics,
                param_selector
            ]
        )

    return model_tab


def data_exploration_tab():
    """Create data exploration tab UI."""
    with gr.Blocks() as data_tab:
        with gr.Row():
            gr.Markdown("## Data Exploration")

        with gr.Row():
            upload_btn = gr.File(label="Upload CSV File")

        with gr.Row():
            gr.Markdown("### Data Summary")

        data_info = gr.Markdown()
        data_head = gr.DataFrame()

        with gr.Row():
            gr.Markdown("### Descriptive Statistics")

        data_stats = gr.DataFrame()

        with gr.Row():
            gr.Markdown("### Data Visualization")

        with gr.Row():
            x_col_select = gr.Dropdown(label="Select X Axis")
            y_col_select = gr.Dropdown(label="Select Y Axis")

        scatter_plot = gr.Plot()

        with gr.Row():
            gr.Markdown("### Correlation Matrix")

        corr_plot = gr.Plot()

        def load_data(file):
            if file is None:
                return "", pd.DataFrame(), pd.DataFrame(), [], [], None, None

            df = pd.read_csv(file.name)

            # Data info
            info_text = f"Shape: {df.shape}"

            # Column options for visualization
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

            return info_text, df.head(), df.describe(), numeric_cols, numeric_cols, None, None

        def update_scatter(file, x_col, y_col):
            if file is None:
                return None

            df = pd.read_csv(file.name)
            plot = create_scatter_plot(df, x_col, y_col)
            return plot

        def update_correlation(file):
            if file is None:
                return None

            df = pd.read_csv(file.name)
            plot = create_correlation_heatmap(df)
            return plot

        # Set up event handlers
        upload_btn.change(
            load_data,
            inputs=[upload_btn],
            outputs=[data_info, data_head, data_stats, x_col_select, y_col_select, scatter_plot, corr_plot]
        )

        x_col_select.change(
            update_scatter,
            inputs=[upload_btn, x_col_select, y_col_select],
            outputs=[scatter_plot]
        )

        y_col_select.change(
            update_scatter,
            inputs=[upload_btn, x_col_select, y_col_select],
            outputs=[scatter_plot]
        )

        upload_btn.change(
            update_correlation,
            inputs=[upload_btn],
            outputs=[corr_plot]
        )

    return data_tab


def create_app():
    """Create the Gradio app."""
    with gr.Blocks(title="{{ cookiecutter.project_name }} Dashboard") as app:
        gr.Markdown("# {{ cookiecutter.project_name }} Dashboard")

        with gr.Tabs():
            with gr.TabItem("Model Performance"):
                model_performance_tab()

            with gr.TabItem("Data Exploration"):
                data_exploration_tab()

    return app


if __name__ == "__main__":
    app = create_app()
    app.launch(server_name="0.0.0.0", server_port=int(os.getenv("PORT", 7860)))
