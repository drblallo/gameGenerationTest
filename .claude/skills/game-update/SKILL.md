---
name: game-update
description: Change files of a game that already works, above all its interface when the designer asks for that ("make the cards larger", "move the score", "use this picture"). Use for finding the code behind what is on the screen, changing only what was asked, choosing what to check again, and sending single files to the draft on the website, also while the designer watches in a match. Not for a new game, and not for releasing it.
---

# Change a game that already works

Change the smallest thing that does what the designer asked, check what it can break, and let them see it soon. How to write
widgets is in the skill `game-interface`, and the rest of the website in `game-publish`.

## 1. Start from the newest files

The designer can change code on the website too. So with a key of the game in the terminal, compare first:

```bash
python tools/site.py compare
```

It changes nothing of yours, and puts the files of the website in `build/website`. For a file that is different, look who changed what:

```bash
git diff --no-index src/ui.rl build/website/src/ui.rl
```

If the website has work that you don't have, bring it into your files, and keep both changes. Ask if they contradict each other.
**What you send replaces the file there**, and nothing keeps the draft from before.

## 2. Find what to change

| The designer talks about | Change |
| --- | --- |
| Size, place, color, text, pictures, buttons, animations | `src/ui.rl` and `images/` |
| What a click does | `map simulation_events` or `map button_content` in `src/ui.rl` |
| Which moves are legal, costs, turns, who wins | `src/game.rl`, with its tests and `rules/game.md`. See `game-rules` |
| How a computer player plays, or what a chart counts | `src/bot.rl`, `src/experiments.rl`. See `game-bots-experiments` |
| How the rules are explained | `rules/game.md` |

- **Asked for a change to the interface? Then don't touch `src/game.rl`.** If it needs something that the game doesn't store, first try
  a function in `ui.rl` that works it out. If that isn't enough, say so and ask, because matches that already started stay on their old version.
- "You can't see that this is allowed" is about the interface, and "this should be allowed" about the rules. If you can't tell, ask.
- Designers often name the code themselves. On the website and in `play-live`, Ctrl and a click on a widget open its rule, such as
  `src/ui.rl`, line 45. Begin there.
- Otherwise, print the screen. Each widget has the line of its rule behind it:

  ```bash
  cmake --build build --target layout
  ```

  For a later screen, play to it with `play_ui`. See `game-interface`.

## 3. Change only that

- Change the rule of that type or field. A rule for `Game.hand[Int]` changes only the hand, and one for `Card` every card. Say which one you chose.
- Keep the names of functions and maps, the order of widgets and the rest of the layout. Don't clean up code on the way.
- Is a request open, such as "make it nicer"? Choose one direction, show a picture, and ask before you draw everything again.
- Look at the screen before and after. `preview` writes `build/preview.png`, so keep a copy of the first.

**The designer can watch here too**, in a window that draws the game again each time you save `ui.rl`, without losing the match:

```bash
cmake --build build --target play-live
```

It needs a display, and runs until they close the window. It only gets new drawing code. After a change to a function, or to the rules, open it again.

## 4. Check what it can break

| Changed | Run |
| --- | --- |
| Only texts, sizes, colors or places in `ui.rl` | `layout`, `preview`, and the later screens that show it |
| Clicks, buttons, `When`, `Switch`, or a function in `ui.rl` | The same, then `fuzz-ui` and `clicks`. Adapt `tests/clicks.py` if the order of the spots changed |
| Who may see what | The same, and look as each player. See the page about privacy in `game-interface` |
| `bot.rl`, `experiments.rl`, `training.rl` | `check` |
| `game.rl` | `check`, `fuzz`, `fuzz-ui`, `clicks`. Bots and experiments may need changes too |

Look at the picture yourself: does it show what was asked, and is everything else as before?

## 5. Send only these files

Do this if the designer gave you a key and wants it on the website. Name the files that you changed:

```bash
python tools/site.py send src/ui.rl
```

It puts them in the draft, keeps all other files, waits until it is built, and prints the result. Players don't see the draft. If a file that
`ui.rl` imports is new, name that one first. To delete or rename a file, send everything with `upload`.

**If the designer has "Change how it looks" open in a match, their board follows within seconds.** You know what you changed, so say
whether drawing it again is enough:

| You changed | Send it |
| --- | --- |
| Only maps and widgets, such as a size in `map to_scene:` | `python tools/site.py send src/ui.rl` |
| A function, a class, an enum or a constant in `ui.rl` or in what it imports | `python tools/site.py send src/ui.rl --rebuild` |
| Pictures or fonts | `python tools/site.py send images/card.png src/ui.rl --rebuild` |
| You aren't sure | With `--rebuild`. It takes up to a minute longer, and is never wrong |

Without `--rebuild`, a changed function keeps doing what it did before in that match, and it looks as if your change didn't work. The
match stays in the same position. A change to the rules reaches only new matches.

If it ends with `state: failed`, the board stays as it was. Fix it here, and send it again. Releasing the draft is another step, only when
the designer asks for it. See `game-publish`.

## 6. Say what changed

Tell the designer what looks different and where to see it, which rule or function you changed, what you ran, and whether it is only here, in
the draft, or released. Update `docs/implementation.md` if it says something else now.
