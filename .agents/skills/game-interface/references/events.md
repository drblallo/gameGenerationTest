# Clicks and rules

## What a click does

`map simulation_events` gives a click to a part of the game. The widget that shows this part takes it:

```
map simulation_events:
    for<X, Y> Game.board[Y][X] -> OnClick<GameMark, X, Y>
    for<I> Game.units[I] -> Events<OnClick<Select<"unit">, I>, OnRightClick<GameShoot, Selected<"unit">, I>>
```

| Event | What it does |
| --- | --- |
| `OnClick<GameMark, X, Y>` | Makes the move, with its arguments in order |
| `OnRightClick<...>` | The same for the right button. Touch screens have none, so don't let a move depend on it alone |
| `OnClick<Select<"unit">, I>` | Remembers I. A second click forgets it |
| `OnHover<Select<"looked">, I>` | Remembers what is under the mouse, for a `Tooltip<"looked", ...>` |
| `Events<...>` | Several of these at once |
| `FirstLegal<..., ...>` | The first that is legal |
| `OnClick<ActionFrom<f>, I>` | A function gets the game and I, and returns the move |

`Square`, `Switch`, `PictureOf`, `Ring`, `Filled`, `Disc`, `Framed` and `Button` take clicks. For others, or to choose one widget of
several, put `WithEvents<widget, OnClick<...>>` into `to_scene`.

When things overlap, the click goes to the topmost one that has a legal move.

## Where the arguments come from

| Write | It gives |
| --- | --- |
| `X`, `Y`, `I` | The position in the path at the left. The first `[]` is the outer list, so rows come first |
| `Constant<1>` | Always this number. For a `Bool` 0 or 1, for an enum its position |
| `Selected<"unit">` | What was selected. Until then the move isn't legal |
| `Get<I, Unit.id>` | A field of that element |
| `Add<I, Constant<1>>` | A sum, such as for a `BInt<1, 7>` |
| `Call<f, I>` | The `Int` that a function returns for the game and I |

A `Grid<3>` over one array of nine gives a single position from 0 to 8.

Buttons ask `map argument` instead. One argument may be left without a rule: it becomes the choice.

```
map argument:
    GameHeal.unit -> Selected<"unit">
    GameHeal.amount -> Constant<1>
    GameMove.position.x -> Constant<3>
```

`GameMove.position.x` is a field of an argument that is a class. A click can't fill in a list or a text, so give moves no such arguments.

## Which rule wins

- The whole place comes first, such as `Game.player.health`, then shorter ones, `Player.health`, and last the type, `Int`.
- Two rules for the same place are an error.
- `[Int]` means any position.
- To see what was chosen, read the file and line behind each widget in `layout`.

## Click on something that a function returns

What `Computed` shows isn't at its place in the game, so rules for `Game.units[I]` don't reach it. Begin the rule at the type that the
function returns:

```rl
import action
import bounded_arg
import collections.vector
import ui.scene

@classes
act play() -> Game:
    frm gold = 5
    act buy(BInt<0, 3> kind) { kind.value < gold }

cls Offer:
    String text
    Int kind

cls Offers:
    Vector<Offer> list

fun offers(Game game) -> Offers:
    let result : Offers
    let kind = 0
    while kind != 3:
        let offer : Offer
        offer.text = "Ship "s + to_string(kind)
        offer.kind = kind
        result.list.append(offer)
        kind = kind + 1
    return result

map to_scene:
    Game -> Computed<offers, Field<Offers.list, List<Framed<Field<Offer.text>>>>>

map simulation_events:
    for<I> Offers.list[I] -> OnClick<GameBuy, Get<I, Offer.kind>>
```
