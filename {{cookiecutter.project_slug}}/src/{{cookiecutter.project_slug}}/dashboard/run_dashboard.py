"""Script to run the dashboard with the selected UI framework."""

import os
import argparse
import importlib.util
import subprocess
import sys


def check_module_installed(module_name):
    """Check if a module is installed."""
    return importlib.util.find_spec(module_name) is not None


def run_streamlit_dashboard():
    """Run the Streamlit dashboard."""
    if not check_module_installed("streamlit"):
        print("Streamlit is not installed. Please install it first.")
        return False

    # Run the Streamlit dashboard
    dashboard_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "app.py"
    )

    if not os.path.exists(dashboard_path):
        print(f"Dashboard file not found: {dashboard_path}")
        return False

    port = os.getenv("PORT", "8501")
    cmd = [
        "streamlit", "run", dashboard_path,
        "--server.port", port,
        "--server.address", "0.0.0.0"
    ]

    print(f"Running Streamlit dashboard on port {port}...")
    subprocess.run(cmd)
    return True


def run_gradio_dashboard():
    """Run the Gradio dashboard."""
    if not check_module_installed("gradio"):
        print("Gradio is not installed. Please install it first.")
        return False

    # Check for gradio_app.py first, then fall back to app.py
    dashboard_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "gradio_app.py"
    )

    if not os.path.exists(dashboard_path):
        dashboard_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "app.py"
        )

    if not os.path.exists(dashboard_path):
        print(f"Dashboard file not found: {dashboard_path}")
        return False

    # Import and run the Gradio app
    import importlib.util
    spec = importlib.util.spec_from_file_location("dashboard", dashboard_path)
    dashboard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dashboard)

    # Run the app
    port = int(os.getenv("PORT", "7860"))
    print(f"Running Gradio dashboard on port {port}...")

    # Check if create_app function exists
    if hasattr(dashboard, "create_app"):
        app = dashboard.create_app()
        app.launch(server_name="0.0.0.0", server_port=port)
    else:
        # Assuming the app is directly defined
        dashboard.app.launch(server_name="0.0.0.0", server_port=port)

    return True


def main():
    """Main function to run the dashboard."""
    parser = argparse.ArgumentParser(description="Run the dashboard.")
    parser.add_argument(
        "--framework",
        choices=["streamlit", "gradio", "auto"],
        default="auto",
        help="UI framework to use for the dashboard"
    )

    args = parser.parse_args()

    if args.framework == "auto":
        # Try Streamlit first, then Gradio
        streamlit_installed = check_module_installed("streamlit")
        gradio_installed = check_module_installed("gradio")

        if streamlit_installed:
            success = run_streamlit_dashboard()
            if success:
                return

        if gradio_installed:
            success = run_gradio_dashboard()
            if success:
                return

        print("No supported UI framework found. Please install either Streamlit or Gradio.")

    elif args.framework == "streamlit":
        if not run_streamlit_dashboard():
            sys.exit(1)

    elif args.framework == "gradio":
        if not run_gradio_dashboard():
            sys.exit(1)


if __name__ == "__main__":
    main()
