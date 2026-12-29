# Keeping secrets on the screen

`Hidden` and `HiddenInformation` keep a value from trained players. On the screen, `HiddenInformation` shows only to its `owner`, and
`Hidden` never. But a function in `ui.rl` can read everything, so you have to check who looks.

## Who looks

A function of `Computed`, `When`, `PlacedAt`, `ComputedFor` and the others can take one more `Int` at the end:

| Viewer | Who that is |
| --- | --- |
| 0, 1, ... | That player |
| -1 | Somebody who may only see what is public, such as a guest |
| -2 | Somebody who sees everything, such as you while testing |

```
fun hint(Game game, Int viewer) -> String { viewer == -2 or viewer == game.player.value }:
```

Without that argument, everybody sees the result. For values with an `owner`, `OwnerOnly<widget, for_others>` is enough. For a
class of your own, call the field `owner`.

## What gives a secret away

- A public field that is calculated from it, such as `has_pair`
- A text such as "You can't pay", a number of cards, a different color, or a tooltip
- **Legal moves.** The targets are always those of the player who acts. If only a player with a 7 can knock, a screen that
  shows the button to everybody shows the 7
- How long an animation or a bot takes, or how many steps it makes
- The moves of the match. In a browser, all of them are in the memory of the page. This can't be hidden there

## Test it

1. **As text.** Look with the eyes of each player, in the middle of a game too:

   ```bash
   printf 'player 0\nplayer 1\nplayer -1\nquit\n' | rlc src/ui.rl src/training.rl -i src --interpret=play_ui
   ```
2. **As pixels.** Change only the secret, and compare the pictures of somebody who may not know it. They have to be the same.
   [examples/hotseat/check.py](../../../../examples/hotseat/check.py) does that.
3. **In observations**, if somebody trains players. See the skill `game-training`.

## Several people at one screen

They need a cover between turns: hide the table, say who comes next, and show it only after that player clicks **Ready**. The cover always
looks the same. [examples/hotseat](../../../../examples/hotseat/README.md) is a small working one, with its test:

```bash
cmake --build build --target check-privacy
```

On the website, each player has a screen of their own.
