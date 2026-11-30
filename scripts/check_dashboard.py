"""Smoke test the Streamlit app after building the fixture."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    app = AppTest.from_file(str(ROOT / "dashboard.py"), default_timeout=30).run()
    assert not app.exception, list(app.exception)
    assert app.metric[0].value == "100", app.metric[0].value
    assert app.metric[2].value == "80.0%", app.metric[2].value
    print("Dashboard metrics match fixture.")
