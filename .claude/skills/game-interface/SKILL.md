---
name: game-interface
description: Build or change how a Rulebook game looks and what a click does, in src/ui.rl, with pictures in images/ and mouse tests in tests/clicks.py. Use for layout, buttons, boards, cards, colors, animations, private screens, a move that has no button, or anything that fuzz-ui, layout, preview or clicks reports. Not for the rules themselves and not for uploading.
---

# The interface of a game

`src/ui.rl` says which widget shows each part of the game, and which move a click makes. `rlc` turns it into a page. Don't draw
with Python, pygame, HTML or JavaScript of your own: the website takes only `ui.rl` and pictures.

Start when the rules pass `check` and `fuzz`. Never repeat a rule here: the interface asks the game what is legal. For the
language itself, use the skill `rulebook-language`.

## Read more only when you need it

| You need | Open |
| --- | --- |
| A whole pattern: board, pieces, hand, map, panel, tooltip, animation | [references/recipes.md](references/recipes.md) |
| Which widget to use | [references/widgets.md](references/widgets.md) |
| Clicks, arguments of moves, which rule wins | [references/events.md](references/events.md) |
| Secrets, or several people at one screen | [references/privacy.md](references/privacy.md) |
| How the page is built, options of its address, how to test it | [docs/browser.md](../../../docs/browser.md) |

## The smallest one

```rl
import action
import bounded_arg
import ui.scene

@classes
act play() -> Game:
  frm lights : BInt<0, 8>
  lights = 7
  while lights.value > 0:
    act take(BInt<1, 3> amount) { amount.value <= lights.value }
    lights.value = lights.value - amount.value

fun status(Game game) -> String:
  if game.is_done():
    return "The last light is gone"s
  return to_string(game.lights.value) + " lights are left"s

map button_content:
  GameTake -> Field<GameTake.amount, Label<Text{prefix: "Take "}>>

map to_scene:
  Game -> Column<Computed<status, Label<Text{}>>, ActionButtons<GameTake>>
```

In a project, the game is in `src/game.rl`, and `src/ui.rl` begins with `import game` and `import ui.scene`. `act take` is
called `GameTake` here.

- `Field<Game.board>` takes one step, from the type that is shown there. For more, nest it:
  `Field<Game.board, Field<Board.slots>>`, and not `Field<Game.board.slots>`. Or give `Board` a rule of its own.
- `Computed<f, widget>` shows what a function returns. The function must not change the game, and **arguments are references**, so
  copy before you count something down. It can't share its name with another function.
- A part without a rule gets a plain look, so begin with one rule and add more.

## One rule for each type

Let the rule for `Game` say only where things go, and give each type and field a rule for how it looks:

```
map to_scene:
  Game -> Column<Field<Game.panels>, Field<Game.board>, ActionButtons<GamePass>>
  Game.board -> Grid2D
  Mark -> Switch<Square<Style{}>, Square<Style{text: "X"}>, Square<Style{text: "O"}>>
  Panel -> Row<Field<Panel.name>, Field<Panel.points>>

map simulation_events:
  for<X, Y> Game.board[Y][X] -> OnClick<GameMark, X, Y>
```

- `Mark` is every value of that type, `Panel.points` that field, and `Game.hands[Int]` each element. The more exact one wins.
- So don't copy an array in a function, nor work out the place of a click: `for<X, Y>` gives it.
- Rules also draw what a function or a move holds: `Computed<panels, Grid<3>>` uses the rule for `Panel`, and in `map button_content`
  `GamePlay -> Field<GamePlay.card>` the one for `Card`. An `enum` often replaces a number and a function that explains it.
- A `using` name isn't a type of its own: a rule for `using Card = BInt<0, 52>` is for every `BInt<0, 52>`.
- What reads better as one tree can stay one. Name the parts of a large tree: `using Tiles = Layers<...>`.

## Work on text first

Each step is much faster than the next one. Go back to the first after a change.

1. **Look at it, and check it strictly.** Both take a fraction of a second, without compiling the game:

   ```bash
   cmake --build build --target layout
   ```

   It writes the page's code, which stops at mistakes in your rules, and then prints the first screen: each widget with its place and
   size, the rule that drew it, and `target 0: GameTake {amount: 1}` for what a click does. The printed screen alone forgives
   some mistakes and just leaves a widget out, so don't skip the first half.
2. **Look at later screens**: every phase, full hands, the end, and the view of each player.

   ```bash
   printf 'click 1\nplayer 1\nquit\n' | rlc src/ui.rl src/training.rl -i src --interpret=play_ui
   ```

   `click N` clicks target N. `move N` plays one from the list `legal, but nothing to click`. `player N` changes who looks, and
   `player -1` sees only what is public. The first screen is the public one. A command that isn't possible ends it with an error.
3. **Let the fuzzer click** through random games, after every change to `ui.rl` or to the moves:

   ```bash
   cmake --build build --target fuzz-ui
   ```
4. **Look at pictures**, for what text can't show. Run these one after the other, because both build the page:

   ```bash
   cmake --build build --target preview
   ```

   ```bash
   cmake --build build --target clicks
   ```

   `preview` writes `build/preview.png`. Adapt `tests/clicks.py` to the game: a legal click, one that isn't legal, a turn of
   a bot, and a whole game. Take pictures in the middle and at the end too, with `page.screenshot(path=...)`, and look at them.

Then offer the designer `play`, and explain the controls.

## When `fuzz-ui` stops

| It says | Do this |
| --- | --- |
| `# nothing to click for GameTake {amount: 1}` | A legal move has no target, or it is covered or outside of the window. Compare the places and sizes |
| The same, for a move that luck makes | `tests/fuzz_ui.rl` has to `import training`, so that it knows whose turn it is, and `get_current_player` has to answer -1 |
| `# player 0 has nothing to click` | A phase has no controls |
| `# nothing can be done, but the game is not over` | The rules are stuck. Fix those first |
| `# a function of the interface changes the game` | A function in `ui.rl` writes to its argument |
| An error with a file and a line | It failed there, such as an index outside of a list |

Print the screens that led there. The last one is the broken one:

```bash
stdbuf -o0 build/trace/ui -detect_leaks=0 build/crash-HASH 2>&1 | sed '/ERROR: libFuzzer/,$d'
```

The lines `click N`, `move N` and `player N` in it are commands for `play_ui`. After the fix, run the saved input and `fuzz-ui`
again. Don't make a legal move illegal to silence it. If a move shouldn't have a button, ask the designer. Then name it in
`fun needs_no_click(AnyGameAction action) -> Bool:` in `ui.rl`, with `return action is GameSkip`.

## When the rules of the interface don't fit

| Message | Cause |
| --- | --- |
| `expected a path to one field of the shown type` | Two steps in one `Field`. Nest it |
| `field path must start at the shown type Game` | The widget is shown for another type than the path begins with |
| `ActionButtons can choose the value of one argument only` | Say in `map argument` where the others come from, or use one enum |
| `this Switch has 1 widget, but BInt<0, 2> has 2 values` | One widget for each value |
| `GameMove expects 3 UI bindings, received 1` | Give a click every argument of the move |
| `no clickable target for simulation events` | A `Label` or `Row` takes no clicks. Put a `Square`, `Framed` or picture there, or use `WithEvents` |
| `Circle is not a Drawable` | It is only the shape. Write `Ring<Circle{radius: 9}>` |
| `overloaded function hp cannot be a template argument` | Another function has this name, maybe in the library. Rename yours |
| `the parameter Q of Field expects a type, not the value "round"` | Old code. `Field<"round">` is `Field<Game.round>` now |
| `Multiple definitions of compile time function to_scene` | Two rules for the same part |
| Nothing, but a rule has no effect | The name of the map is wrong, such as the old `button_face` for `button_content`, or a more exact rule wins |

## Before you call it done

- The screen says whose turn it is, what they can do, and who won, also for a tie.
- Nothing overlaps or is cut off, with the longest texts and the fullest boards.
- A click off the diagonal lands in the right row and column.
- What isn't legal looks different, and does nothing.
- No player sees a secret of another one, also not from colors, texts, tooltips, legal moves or animations.
- Pictures are PNG, JPEG or WebP in `images/`, named from there: `Picture<"string.png", 440, 110>`. `images/cover.png` is 4:3 and
  at most 1 MB.
