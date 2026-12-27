"""Plays the starter with the mouse in a real browser, on the page that `web` builds."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools"))
from browser import click, game_page

LIGHTS = "table.state.game.lights.value"

with game_page(sys.argv[1]) as page:
    take_one, take_two = 0, 1
    for remaining in (5, 3, 1):
        click(page, take_two)
        assert page.evaluate(LIGHTS) == remaining
    # disabled, because only one light is left
    click(page, take_two)
    assert page.evaluate(LIGHTS) == 1
    click(page, take_one)
    assert page.evaluate("table.state.is_done() && table.state.game.player.value === 1")

with game_page(sys.argv[1], "?bot=expert&seat=1") as page:
    click(page, 0)
    page.wait_for_function(f"{LIGHTS} < 6")
    assert page.evaluate("table.state.game.player.value") == 0
print("The buttons work, and the bot answers.")
