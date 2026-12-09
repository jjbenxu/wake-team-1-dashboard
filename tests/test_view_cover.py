"""Make it yours: the cover page (views/cover.py), the first screen in the menu.

It shows the database's name, the stakeholder brief word for word, the
half-court drawing with its "illustrative, not to scale" label, and three
claim cards. Each card names a claim from the brief, shows one key figure, and
links to its section. The cards add no query: every figure must equal the one
its section shows (and the spec's value for it).
"""

import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard import court
from dashboard.metrics import win_share_by_group

ROOT = Path(__file__).resolve().parent.parent
BRIEF = (ROOT / "briefs" / "stakeholder-email.md").read_text(encoding="utf-8")

# The figures on the three cards, as the spec gives them (AC-24, AC-22).
CARD_FIGURES = {
    "shift": ["38.8%", "3.8%"],
    "wins": ["58.5%", "38.0%", "48.8%"],
    "lopsided": ["15.6%", "12.8%"],
}


def run_page(name: str) -> AppTest:
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        at = AppTest.from_file(str(ROOT / "views" / f"{name}.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not at.exception, at.exception
    return at


def page_text(at: AppTest) -> str:
    """Everything a reader can read on the page: markdown, headings, captions, tiles, html."""
    parts = []
    for kind in ("markdown", "title", "header", "subheader", "caption", "info"):
        parts += [str(e.value) for e in at.get(kind)]
    for tile in at.get("metric"):
        parts += [str(tile.label), str(tile.value), str(tile.delta)]
    parts += [str(e.proto.body) for e in at.get("html")]
    return "\n".join(parts)


# ---- offline: the drawing and the menu --------------------------------------

def test_drawing_is_valid_svg_with_a_solid_and_a_dashed_line():
    root = ET.fromstring(court.HALF_COURT)  # raises if the markup is broken
    assert root.tag.endswith("svg")
    paths = [e for e in root.iter() if e.tag.endswith("path")]
    dashed = [p for p in paths if p.get("stroke-dasharray")]
    solid_ember = [p for p in paths if p.get("stroke") == court.CURRENT and not p.get("stroke-dasharray")]
    assert len(dashed) == 1 and dashed[0].get("stroke") == court.PROPOSED
    assert len(solid_ember) == 1


def test_drawing_is_labeled_illustrative():
    assert "illustrative, not to scale" in court.LEGEND.lower()
    assert "Proposed" in court.LEGEND and "Current" in court.LEGEND


def test_cover_is_first_in_the_menu():
    source = (ROOT / "streamlit_app.py").read_text(encoding="utf-8")
    first_page = re.search(r"st\.Page\(([^,]+),", source).group(1)
    assert "cover.py" in first_page
    assert "default=True" in source.split("cover.py")[1].split("\n")[0]


# ---- on the page (needs the database) ---------------------------------------

@pytest.fixture(scope="module")
def cover(engine):
    return run_page("cover")


def test_cover_names_the_database(cover):
    assert "Database: courtside" in page_text(cover)


def test_cover_shows_the_brief_word_for_word(cover):
    assert BRIEF.strip() in page_text(cover)


def test_cover_scope_note_is_in_the_house_style(cover):
    text = page_text(cover)
    assert 'class="scope-note"' in text
    assert "Preseason and All-Star games excluded." in text
    assert not cover.get("info"), "the scope note must not be the default blue info box"


@pytest.fixture(scope="module")
def app(engine):
    """The whole app, opened the way a viewer opens it: the cover is the first page."""
    here = os.getcwd()
    os.chdir(ROOT)
    try:
        at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
    finally:
        os.chdir(here)
    assert not at.exception, at.exception
    return at


def test_cover_draws_the_half_court_as_an_image(app):
    assert len(app.get("image")) == 1, "the half-court drawing must be one image element"
    assert "illustrative, not to scale" in page_text(app).lower()


def test_cover_has_three_claim_cards_linking_to_their_sections(app):
    text = page_text(app)
    for claim in ("Claim 1", "Claim 2", "Claim 3"):
        assert claim in text
    links = [(e.proto.page, e.proto.label) for e in app.get("page_link")]
    cards = [page for page, label in links if label.startswith("See the evidence")]
    assert cards == ["shift", "wins", "lopsided"]
    menu = [page for page, label in links if not label.startswith("See the evidence")]
    assert menu == ["bottom-line", "shift", "wins", "lopsided", "playoffs"]


@pytest.mark.parametrize("section", sorted(CARD_FIGURES))
def test_card_figures_match_the_spec_and_the_section(cover, section):
    on_cover = page_text(cover)
    on_section = page_text(run_page(section))
    for figure in CARD_FIGURES[section]:
        assert figure in on_cover, f"{figure} missing from the {section} card"
        if section == "wins" and figure == "48.8%":
            continue  # the bottom five by attempts: checked against the data below
        assert figure in on_section, f"{figure} on the card is not on the {section} page"


def test_bottom_five_by_attempts_figure_matches_the_data(engine, cover):
    groups = win_share_by_group(engine)
    row = groups[(groups["measure"] == "attempts") & (groups["team_group"] == "bottom")
                 & (groups["season"] == 2022)]
    assert f"{float(row['value'].iloc[0]):.1%}" == "48.8%"
    assert "48.8%" in page_text(cover)
