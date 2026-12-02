"""The app shell: one home for the five screens, each stating what was counted.

AC-7 (question 2): Given any screen, when it loads, then it shows the
committee sentence.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "streamlit_app.py")

SENTENCE = (
    "We counted each deal once at its sale price, using sales of $50,000 or "
    "more and leaving out stand-alone parking spaces and storage units."
)

# The five screens in spec.md, as files the navigation points at.
SCREENS = [
    "screens/overview.py",
    "screens/market_pulse.py",
    "screens/neighborhood_momentum.py",
    "screens/property_premiums.py",
    "screens/bulk_deals.py",
]


def _text_on_page(at: AppTest) -> list[str]:
    return [element.value for element in list(at.markdown) + list(at.caption)]


@pytest.mark.parametrize("screen", SCREENS)
def test_ac7_committee_sentence_on_every_screen(screen):
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, at.exception
    at.switch_page(screen).run()
    assert not at.exception, at.exception
    assert any(SENTENCE in text for text in _text_on_page(at))
