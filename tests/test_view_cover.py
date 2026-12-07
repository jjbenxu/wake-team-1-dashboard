"""Make it yours: the cover page (views/cover.py), the first screen in the menu.

It must show the database's name and the stakeholder brief word for word, and
carry the half-court drawing with its "illustrative, not to scale" label. The
cover shows no new number, so there is no figure to reconcile.
"""

import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
BRIEF = (ROOT / "briefs" / "stakeholder-email.md").read_text(encoding="utf-8")


def _page_text(at: AppTest) -> str:
    parts = [m.value for m in at.markdown] + [e.value for e in at.get("html")]
    return "\n".join(parts)


def _open() -> AppTest:
    at = AppTest.from_file(str(ROOT / "views" / "cover.py"), default_timeout=30).run()
    assert not at.exception
    return at


def test_cover_names_the_database():
    assert "Database: courtside" in _page_text(_open())


def test_cover_shows_the_brief_word_for_word():
    assert BRIEF.strip() in _page_text(_open())


def test_cover_has_the_half_court_drawing_and_its_label():
    text = _page_text(_open())
    assert "<svg" in text
    assert "illustrative, not to scale" in text.lower()
    assert "stroke-dasharray" in text  # the proposed line is dashed
    assert re.search(r"Proposed", text)


def test_cover_is_first_in_the_menu():
    source = (ROOT / "streamlit_app.py").read_text(encoding="utf-8")
    first_page = re.search(r"st\.Page\(([^,]+),", source).group(1)
    assert "cover.py" in first_page
    assert "default=True" in source.split("cover.py")[1].split("\n")[0]
