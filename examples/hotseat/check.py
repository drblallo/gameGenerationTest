"""Compares the pixels of the private turns example, with one card changed that some viewers must not see."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from browser import click, game_page

CHANGE = "() => { const card = table.state.game.cards.at(0); card.value = card.value === 7 ? 6 : 7; table.show(); }"

with game_page(sys.argv[1]) as page:
    def compare_secret(visible):
        old = page.screenshot()
        page.evaluate(CHANGE)
        assert (page.screenshot() != old) == visible

    for seat in (0, 1):
        assert page.inner_text("#whom") == f"Pass the screen to player {seat}"
        assert not page.is_visible("canvas")
        compare_secret(False)
        page.click("#ready")
        compare_secret(seat == 0)
        click(page, 0)
    assert page.evaluate("table.state.is_done()") and page.is_visible("canvas")
    compare_secret(False)
print("Nobody sees the card of somebody else.")
