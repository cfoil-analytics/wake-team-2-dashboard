"""Shared test setup: one database connection for the whole test run.

Tests that need the database ask for the `engine` fixture. When
.streamlit/secrets.toml does not exist yet, those tests are skipped with a
note saying so, and the offline tests still run.
"""

from pathlib import Path

import pytest
from sqlalchemy import text

from dashboard import db

SECRETS = Path(__file__).resolve().parent.parent / ".streamlit" / "secrets.toml"


@pytest.fixture(scope="session")
def engine():
    if not SECRETS.is_file():
        pytest.skip(
            "No .streamlit/secrets.toml yet: copy secrets.toml.example and fill it in"
        )
    eng = db.engine_from_secrets(SECRETS)
    yield eng
    eng.dispose()


@pytest.fixture(autouse=True)
def forget_secrets():
    # Running the app loads the real secrets into Streamlit's in-process cache;
    # clear it so later tests that point the app at another folder start fresh.
    yield
    from streamlit.runtime.secrets import secrets_singleton

    secrets_singleton._reset()


def scalar(engine, sql: str, params: dict | None = None):
    """The single value an independent SQL query returns."""
    with engine.connect() as conn:
        return conn.execute(text(sql), params or {}).scalar_one()


# ---- helpers for tests that open a screen of the running app ----

APP = str(SECRETS.parent.parent / "streamlit_app.py")


def open_screen(screen: str, **widgets) -> "AppTest":
    """Run the app, go to one screen (a file in screens/) and return it.

    widgets: optional {label: value} for dropdowns and radios, set before the
    screen's final run, for example open_screen("market_pulse", Borough="Brooklyn").
    """
    from streamlit.testing.v1 import AppTest

    if not SECRETS.is_file():
        pytest.skip("No .streamlit/secrets.toml yet")
    at = AppTest.from_file(APP, default_timeout=180).run()
    at.switch_page(f"screens/{screen}.py").run()
    assert not at.exception, at.exception
    return at


def choose(at, label: str, value):
    """Pick a value in the dropdown or radio with this label, then rerun."""
    for widget in list(at.selectbox) + list(at.radio) + list(at.sidebar.selectbox):
        if widget.label == label:
            widget.set_value(value).run()
            assert not at.exception, at.exception
            return at
    raise AssertionError(f"No dropdown or radio labeled {label!r}")


def figures(at) -> list:
    """Every chart on the screen as a plotly Figure, in page order."""
    import plotly.io as pio

    return [pio.from_json(el.proto.spec) for el in at.get("plotly_chart")]


def figure_with(at, trace_name: str):
    """The first chart that has a line or bar group called trace_name."""
    for fig in figures(at):
        if any(trace.name == trace_name for trace in fig.data):
            return fig
    raise AssertionError(f"No chart with a series called {trace_name!r}")


def tile(at, label: str):
    """The number tile with this label."""
    for metric in at.metric:
        if metric.label == label:
            return metric
    raise AssertionError(f"No tile labeled {label!r}; tiles are {[m.label for m in at.metric]}")


def page_text(at) -> str:
    """All the words on the screen, joined: headings, captions, markdown."""
    parts = [e.value for e in list(at.markdown) + list(at.caption) + list(at.subheader) + list(at.header)]
    return "\n".join(str(p) for p in parts)


def numbers(values) -> list[float]:
    """A chart's numbers as a plain list (plotly sends numeric arrays packed)."""
    import base64

    import numpy as np

    if isinstance(values, dict) and "bdata" in values:
        return np.frombuffer(base64.b64decode(values["bdata"]), dtype=np.dtype(values["dtype"])).tolist()
    return [float(v) for v in values]
