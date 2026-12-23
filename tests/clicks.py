"""Exercise both generated buttons and the disabled state without a display."""
from pathlib import Path

import pygame
from rlc import compile, generate_module, stdlib_file
from rlc.pygame_ui import Context, Pictures, Theme, dispatch, draw, window_size

src = Path(__file__).resolve().parents[1] / "src"
ui = str(src / "ui.rl")
entry = stdlib_file("ui/pygame_entry.rl")
root = generate_module("panel", [ui, entry], "emit_ui", rlc_includes=[str(src)]).build()
pygame.font.init()
ctx = Context(Theme(), pictures=Pictures(str(src.parent / "images")))

with compile([ui], rlc_includes=[str(src)]) as program:
    state = program.start()

    def click(amount):
        surface = pygame.Surface(window_size(root, state.state, ctx))
        draw(surface, root, state.state, ctx, state)
        target = ctx.targets[amount - 1]
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=target.rect.center, button=1)
        return dispatch(ctx, state, event)

    for remaining in (5, 3, 1):
        assert click(2)
        assert state.state.lights.value == remaining
    assert not click(2)
    assert state.state.lights.value == 1
    assert click(1)
    assert state.is_done() and state.state.player.value == 1
