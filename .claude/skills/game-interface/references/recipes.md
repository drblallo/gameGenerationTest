# Recipes for `src/ui.rl`

Copy the one that fits, and change the names. They all show the small game below and were all run with `--interpret=show`.
Each has a rule for `Game` with the layout, and rules for the types and fields that say how those look.

- [Pieces on a board, and clicks](#pieces-on-a-board-and-clicks)
- [Choose a piece, then act with it](#choose-a-piece-then-act-with-it)
- [Cards in a hand, only for their owner](#cards-in-a-hand-only-for-their-owner)
- [Pieces on a picture](#pieces-on-a-picture)
- [Status, result and buttons](#status-result-and-buttons)
- [A panel over the board](#a-panel-over-the-board)
- [Details beside the mouse](#details-beside-the-mouse)
- [A large map to zoom](#a-large-map-to-zoom)
- [Colors and looks](#colors-and-looks)
- [Movement and animation](#movement-and-animation)

```rl
# battle.rl
import action
import bounded_arg
import hidden

enum Ground:
  grass
  water

cls Unit:
  BInt<0, 4> x
  BInt<0, 3> y
  BInt<0, 2> player
  Int health

fun is_free(Unit[2] units, Int x, Int y) -> Bool:
  let i = 0
  while i != 2:
    if units[i].x.value == x and units[i].y.value == y:
      return false
    i = i + 1
  return true

@classes
act play() -> Game:
  frm map : Ground[4][3]
  map[1][2] = Ground::water
  frm units : Unit[2]
  units[0].health = 3
  units[1].health = 3
  units[1].player.value = 1
  units[1].x.value = 3
  units[1].y.value = 2
  frm hands : HiddenInformation<BInt<1, 6>>[2]
  hands[1].set_visible_by_player(1)
  frm player : BInt<0, 2>
  frm round = 1
  while units[0].health > 0 and units[1].health > 0 and round < 20:
    actions:
      act move(BInt<0, 2> unit, BInt<0, 4> x, BInt<0, 3> y) {
          units[unit.value].player.value == player.value,
          is_free(units, x.value, y.value)
      }
        units[unit.value].x.value = x.value
        units[unit.value].y.value = y.value
      act shoot(BInt<0, 2> unit, BInt<0, 2> target) {
          units[unit.value].player.value == player.value,
          units[target.value].player.value != player.value
      }
        units[target.value].health = units[target.value].health - 1
      act end_turn()
    player.value = 1 - player.value
    round = round + 1

fun get_current_player(Game g) -> Int:
  if g.is_done():
    return -4
  return g.player.value
```

## Pieces on a board, and clicks

```rl
import battle
import ui.scene

map to_scene:
  Game -> Layers<Field<Game.map>, Field<Game.units>>
  Game.map -> Grid2D
  Game.units -> Scatter<Unit.x, Unit.y>
  Ground -> Switch<Square<Style{color: green}>, Square<Style{color: blue}>>
  Unit -> Field<Unit.player>
  Unit.player -> Switch<
      Square<Style{text: "A", color: red}>,
      Square<Style{text: "B", color: yellow}>
  >

map simulation_events:
  for<X, Y> Game.map[Y][X] -> OnClick<GameMove, Constant<0>, X, Y>
```

- The path has the row first, `[Y][X]`. The move gets its arguments in the order of its `act`, here `unit, x, y`. Test the
  order with a square that isn't on the diagonal.
- `Switch` needs one widget for each value of an enum or a `BInt`, from the smallest on.
- `Layers` draws the first one at the bottom. A click goes to the topmost thing that has a legal move, so pieces don't cover
  their squares.
- For tic-tac-toe there are no pieces: with `enum Mark` and `frm board : Mark[3][3]`, the rule `Mark -> Switch<...>` has an empty
  square, X and O.

## Choose a piece, then act with it

The first click remembers a unit, and the next one uses it:

```rl
import battle
import ui.scene

map to_scene:
  Game -> Column<
      Layers<Field<Game.map>, Field<Game.units>>,
      ActionButtons<GameEndTurn>
  >
  Game.map -> Grid2D
  Game.units -> Scatter<Unit.x, Unit.y>
  Ground -> Switch<Square<Style{color: green}>, Square<Style{color: blue}>>
  Unit -> Field<Unit.player>
  Unit.player -> Switch<
      Square<Style{text: "A", color: red}>,
      Square<Style{text: "B", color: yellow}>
  >

map simulation_events:
  for<X, Y> Game.map[Y][X] -> OnClick<GameMove, Selected<"mine">, X, Y>
  for<I> Game.units[I] -> FirstLegal<
      OnClick<GameShoot, Selected<"mine">, I>,
      OnClick<Select<"mine">, I>
  >
```

`Select<"mine">` and `Selected<"mine">` share a name that you choose. The selection belongs to the screen and not to the game.
While nothing is selected, the moves that need it aren't legal. Test what happens to it after the unit moves or is gone.

## Cards in a hand, only for their owner

```rl
import battle
import ui.scene

fun hint(Game game, Int viewer) -> String { viewer == -2 or viewer == game.player.value }:
  if game.hands[game.player.value].value.value > 3:
    return "A strong card"s
  return "A weak card"s

map to_scene:
  Game -> Column<
      Field<Game.hands>,
      Computed<hint, Label<Text{}>>,
      ActionButtons<GameEndTurn>
  >
  Game.hands -> List<>
  HiddenInformation<BInt<1, 6>> -> OwnerOnly<
      Field<HiddenInformation<BInt<1, 6>>.value>,
      Caption<"Face down">
  >
  HiddenInformation<BInt<1, 6>>.value -> Label<Text{prefix: "Your card: "}>
```

Read [privacy.md](privacy.md) before you call a screen with secrets done.

## Pieces on a picture

For boards that aren't grids, a function says where each thing goes, in pixels from the top left:

```rl
import battle
import ui.scene

cls Pixel:
  Int x
  Int y

fun pixel(Int x, Int y) -> Pixel:
  let result : Pixel
  result.x = x
  result.y = y
  return result

fun unit_at(Game game, Int unit) -> Pixel:
  return pixel(20 + (game.units[unit].x.value * 80), 20 + (game.units[unit].y.value * 80))

fun spot_at(Game game, Int unit, Int x, Int y) -> Pixel:
  return pixel(28 + (x * 80), 28 + (y * 80))

fun whose_unit(Game game) -> Int:
  return game.player.value

map to_scene:
  Game -> Layers<
      Picture<"map.png", 320, 240>,
      Field<Game.units>,
      ActionSpotsAt<
          GameMove,
          spot_at,
          Ring<Circle{radius: 16, width: 4, color: orange}>
      >
  >
  Game.units -> Stacked<PlacedAt<unit_at>>
  Unit -> Field<Unit.player>
  Unit.player -> PictureOf<"ship_{}.png", 40, 40>

map argument:
  GameMove.unit -> Call<whose_unit>
```

- `ActionSpotsAt` shows a target for each legal move, so there is no list of places to write. Its function gets every argument
  of the move, also one that `map argument` decides.
- Two things at the same pixel go side by side. `Stacked` draws them on top of each other.
- Take the same function for the spots of a `PictureHeatmap` in the experiments.

## Status, result and buttons

Say who acts, what they can do and who won:

```rl
import battle
import ui.scene

fun status(Game game) -> String:
  let name = "Player "s + to_string(game.player.value + 1)
  if !game.is_done():
    return name + ", move, shoot or end your turn"s
  if game.units[0].health == game.units[1].health:
    return "A tie"s
  if game.units[0].health > game.units[1].health:
    return "Player 1 wins"s
  return "Player 2 wins"s

fun is_late(Game game) -> Bool:
  return game.round > 15

map to_scene:
  Game -> Column<
      WithSizes<Sizes{font: 24, weight: bold}, Computed<status, Label<Text{}>>>,
      Titled<"Round ", Field<Game.round>>,
      When<is_late, Caption<"The game ends after round 19">>,
      Wrap<320, LegalButtons<GameShoot, GameEndTurn>>
  >

map argument:
  GameShoot.unit -> Call<acting_unit>

fun acting_unit(Game game) -> Int:
  return game.player.value

map button_content:
  GameShoot -> Field<GameShoot.target, Label<Text{prefix: "Shoot unit "}>>
  GameEndTurn -> Caption<"End the turn">
```

- `ActionButtons` has a pale button for what isn't legal now, and `LegalButtons` leaves it out.
- A move can have one argument that the buttons choose. `map argument` has to say where the others come from.
- `map value_titles` names the values: `GameBet.amount -> Titles<["low", "high"]>`. The number of names has to fit.
- In `map button_content` the move is what is shown, so its fields are `GameShoot.target`.

## A panel over the board

```rl
import battle
import ui.scene

fun is_first_round(Game game) -> Bool:
  return game.round == 1

using Panel = Boxed<
    Area{width: 220, padding: 12, radius: 10, color: white, shadow: 6},
    Column<Caption<"Ready?">, Button<"Skip this turn", OnClick<GameEndTurn>>>
>

map to_scene:
  Game -> Layers<Field<Game.map>, When<is_first_round, InputBlocking<Panel>>>
  Game.map -> Grid2D

map simulation_events:
  for<X, Y> Game.map[Y][X] -> OnClick<GameMove, Constant<0>, X, Y>

map to_scene:
  Ground -> Switch<Square<Style{color: green}>, Square<Style{color: blue}>>
```

Without `InputBlocking`, a click on the panel reaches the board behind it. What the panel covers can't be clicked, and
`fuzz-ui` reports the moves that only had a target there.

## Details beside the mouse

```rl
import battle
import ui.scene

using Details = Boxed<
    Area{padding: 8, color: white, border: black},
    Titled<"Health ", Field<Unit.health>>
>

map to_scene:
  Game -> Column<Field<Game.units>, ActionButtons<GameEndTurn>>
  Game.units -> List<>
  Unit -> WithTooltip<Field<Unit.player>, Details>
  Unit.player -> Switch<
      Square<Style{text: "A", color: red}>,
      Square<Style{text: "B", color: yellow}>
  >
```

Put a secret in an `OwnerOnly` here too. For more than one value, use `Tooltip` with `OnHover`, as
`python scripts/stdlib.py ui.drawable` of the skill `rulebook-language` shows.

## A large map to zoom

```rl
import battle
import ui.scene

map to_scene:
  Game -> Row<
      Viewport<View{width: 200, height: 150, max_zoom: 400}, Field<Game.map>>,
      ActionButtons<GameEndTurn>
  >
  Game.map -> Grid2D
  Ground -> Switch<Square<Style{color: green}>, Square<Style{color: blue}>>
```

The wheel zooms and dragging moves. That is no move of the game. `Scaled<50, widget>` only makes something half as large.

## Colors and looks

```rl
import battle
import ui.scene

fun side_color(Unit unit) -> Rgb:
  if unit.player.value == 0:
    return rgb(52, 112, 205)
  return rgb(190, 62, 70)

map to_theme:
  Game -> Theme<Colors{
      background: Rgb{r: 30, g: 34, b: 44},
      text: white,
      button: Rgb{r: 60, g: 70, b: 92}
  }>

map to_scene:
  Game -> Column<
      WithSizes<
          Sizes{square: 60, gap: 2},
          Layers<Field<Game.map>, Field<Game.units>>
      >,
      WithButtons<
          Buttons{color: orange, fade: red, radius: 12, shadow: 4, padding: 12},
          ActionButtons<GameEndTurn>
      >
  >
  Game.map -> Grid2D
  Game.units -> Scatter<Unit.x, Unit.y>
  Ground -> Switch<Square<Style{color: green}>, Square<Style{color: blue}>>
  Unit -> Tinted<
      side_color,
      Layers<
          Ring<Circle{radius: 30, color: tint}>,
          Ring<Circle{radius: 30, width: 4, color: white}>
      >
  >
```

In a rule, write `red` or `Rgb{r: 1, g: 2, b: 3, transparency: 40}`. In a function, write `rgb(1, 2, 3, 40)`. A color of a
rule never changes. `Tinted` takes one from a function, and what is inside uses it where it says `tint`.

## Movement and animation

```rl
import battle
import ui.scene

cls Pixel:
  Int x
  Int y

cls Shot:
  Pixel start
  Pixel end

fun center(Unit unit) -> Pixel:
  let place : Pixel
  place.x = unit.x.value * 70 + 32
  place.y = unit.y.value * 70 + 32
  return place

fun shot(Game game, GameShoot move) -> Shot:
  let result : Shot
  result.start = center(game.units[move.unit.value])
  result.end = center(game.units[move.target.value])
  return result

map to_scene:
  Game -> Column<
      Layers<Field<Game.map>, Field<Game.units>, Animation<GameShoot, shot>>,
      ActionButtons<GameEndTurn>
  >
  Game.map -> Grid2D
  Game.units -> Glides<300, Scatter<Unit.x, Unit.y>>
  Ground -> Switch<Square<Style{color: green}>, Square<Style{color: blue}>>
  Unit -> Field<Unit.player>
  Unit.player -> Switch<
      Square<Style{text: "A", color: red}>,
      Square<Style{text: "B", color: yellow}>
  >
  Shot -> Lasts<
      400,
      Travels<Shot.start, Shot.end, Ring<Circle{radius: 8, color: black}>>
  >
```

- `Glides` knows a piece by its number in the list. Keep pieces in an array and mark those that are gone, or the ones after a removed
  piece slide to the wrong place.
- Everything in an animation has to be in a `Lasts`. The game doesn't wait for it.
- An animation, and how long it takes, can give a secret away.
