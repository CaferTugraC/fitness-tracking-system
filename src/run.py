"""Start the Fitness Tracking System web UI: ``python src/run.py`` -> http://127.0.0.1:5000"""
import os

from fitness_ui import create_app

app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.environ.get("FTS_HOST", "127.0.0.1"),
        port=int(os.environ.get("FTS_PORT", "5000")),
        debug=os.environ.get("FTS_DEBUG") == "1",
    )
