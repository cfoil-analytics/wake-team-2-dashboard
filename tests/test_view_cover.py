"""The app opens on the cover page: database name and the brief, word for word."""

from conftest import APP, SECRETS, page_text
import pytest
from streamlit.testing.v1 import AppTest


def test_app_opens_on_the_brief():
    if not SECRETS.is_file():
        pytest.skip("No .streamlit/secrets.toml yet")
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, at.exception
    shown = page_text(at)
    brief = (SECRETS.parent.parent / "brief.md").read_text(encoding="utf-8")
    assert brief.strip() in shown
    assert "cornerstone" in shown
