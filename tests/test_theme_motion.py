"""Make it yours, stage 3: motion kept light (dashboard/theme.py).

A short basketball intro on the first visit only, one short fade-in per page,
no count-up numbers, and a prefers-reduced-motion rule that turns animation off.
"""

import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

from dashboard import theme

ROOT = Path(__file__).resolve().parent.parent


def _html(at: AppTest) -> str:
    return "\n".join(str(e.proto.body) for e in at.get("html"))


def _themed_page() -> AppTest:
    """A tiny page that only calls the theme, so no database is needed."""
    script = "import streamlit as st\nfrom dashboard import theme\ntheme.apply('shift', 'Question 01 · Shift')\n"
    return AppTest.from_string(script, default_timeout=30)


def test_intro_plays_on_the_first_visit_only():
    at = _themed_page().run()
    assert not at.exception
    assert 'class="intro-overlay"' in _html(at)
    at.run()  # the same visitor, a later rerun (a filter, another page)
    assert 'class="intro-overlay"' not in _html(at)


def test_intro_is_under_one_second():
    assert 0 < theme.INTRO_SECONDS < 1


def test_each_page_gets_one_short_fade_in():
    css = _html(_themed_page().run())
    assert "@keyframes fade-shift" in css
    assert theme.FADE_SECONDS <= 0.6
    other = AppTest.from_string(
        "import streamlit as st\nfrom dashboard import theme\ntheme.apply('wins')\n").run()
    assert "@keyframes fade-wins" in _html(other)  # a new name per page, so the fade replays on navigation


def test_reduced_motion_turns_animation_off_and_hides_the_intro():
    css = _html(_themed_page().run())
    block = re.search(r"@media \(prefers-reduced-motion: reduce\)\s*\{(.*?)\}\s*\}", css, re.S).group(1)
    assert "animation: none" in block and "transition: none" in block
    assert ".intro-overlay" in block and "display: none" in block


def test_no_count_up_numbers():
    source = (ROOT / "dashboard" / "theme.py").read_text(encoding="utf-8").lower()
    assert "counter-reset" not in source and "@property" not in source
