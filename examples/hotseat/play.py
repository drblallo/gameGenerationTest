"""A shared screen with private turns, including a headless privacy check."""
from pathlib import Path
import sys

import pygame
from rlc import compile, generate_module, stdlib_file
from rlc.pygame_ui import Context, Theme
from handoff import Hotseat


def check(view, root):
    def pixels():
        surface = pygame.Surface(view.size(root))
        view.paint(surface, root)
        return surface.get_size(), pygame.image.tobytes(surface, "RGB")

    def click(position):
        return view.click(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=1))

    def compare_secret(visible):
        old = pixels()
        card = view.state.state.cards[0]
        card.value = 6 if card.value == 7 else 7
        assert (pixels() != old) == visible

    for seat in (0, 1):
        assert view.state.busy and view.ctx.viewer is None and view.covered
        compare_secret(False)
        assert not view.ctx.targets and not click((2, 2))
        assert click(view.button.center)
        assert view.ctx.viewer == seat and not view.state.busy
        compare_secret(seat == 0)
        assert click(view.ctx.targets[0].rect.center)
    assert view.state.is_done() and view.ctx.viewer is None
    compare_secret(False)


def play(view, root):
    pygame.display.init()
    clock = pygame.time.Clock()
    surface = None
    while True:
        if surface is None or surface.get_size() != view.size(root):
            surface = pygame.display.set_mode(view.size(root))
        view.paint(surface, root)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.MOUSEBUTTONDOWN and view.click(event):
                break
        clock.tick(30)


if __name__ == "__main__":
    pygame.font.init()
    source = str(Path(__file__).with_name("cards.rl"))
    root = generate_module("cards", [source, stdlib_file("ui/pygame_entry.rl")], "emit_ui").build()
    with compile([source]) as game:
        state = game.start()
        view = Hotseat(state, Context(Theme(), state))
        (check if "--check" in sys.argv else play)(view, root)
