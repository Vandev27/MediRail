import os
import sys
import tempfile


if __name__ == "__main__":
    runtime_dir = os.environ.get(
        "DATA_DIR",
        os.path.join(tempfile.gettempdir(), "medirail-assist-runtime"),
    )
    streamlit_dir = os.path.join(runtime_dir, ".streamlit")
    matplotlib_dir = os.path.join(runtime_dir, ".config", "matplotlib")
    os.makedirs(streamlit_dir, exist_ok=True)
    os.makedirs(matplotlib_dir, exist_ok=True)
    os.environ["HOME"] = runtime_dir
    os.environ["MPLCONFIGDIR"] = matplotlib_dir

    from streamlit.web import cli as stcli

    sys.argv = [
        "streamlit",
        "run",
        "app.py",
        "--server.address",
        "0.0.0.0",
        "--server.port",
        os.environ["PORT"],
        "--server.headless",
        "true",
    ]
    sys.exit(stcli.main())
