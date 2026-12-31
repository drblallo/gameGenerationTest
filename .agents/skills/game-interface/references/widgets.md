# Which widget?

`python scripts/stdlib.py ui.drawable`, in the folder of the skill `rulebook-language`, has all of them with an example each.
That page is long, so search it for the name. `import ui.scene` brings them all.

## Values

| You want to show | Widget |
| --- | --- |
| A number or a text | `Label<Text{prefix: "Turn ", suffix: " of 10"}>`. An `Int`, `BInt` or `String` works |
| The name of an enum value | `EnumLabel` |
| A picture for each value | `PictureOf<"cards/{}.png", 90, 126>`. The number, or the name of the enum value, takes the place of `{}` |
| Another widget for each value | `Switch<first, second, ...>`, for a `BInt` or an enum, with one for every value |
| A fixed text or picture | `Caption<"Hello">`, `Picture<"map.png", 880, 600>` |
| A long text | `Paragraph<220>`, which starts a new line after 220 pixels |
| What a function returns | `Computed<f, widget>`. With numbers after the game: `ComputedFor<f, widget, Selected<"unit">>` |
| Something only at times | `When<is_last, widget, other>`. Without the second one, it shows nothing |
| Whatever a variable of several types holds | `CurrentValue` |
| Nothing | `Unseen` |
| An empty place that can be clicked, such as a square over a picture of the board | `Boxed<Area{width: 60, height: 60}, Unseen>`. `Unseen` alone leaves nothing to click |

A function with a condition, `fun hint(Game game) -> String { !game.is_done() }`, shows nothing while that is false.

## Fields and lists

| You want | Widget |
| --- | --- |
| One field | `Field<Game.turn>`, or with a look: `Field<Game.turn, Label<Text{}>>` |
| Some fields with names, or all | `NamedFields<Player.gold, Player.points>`, `Fields<>`, or `Unnamed` without names |
| A list, downwards or in rows of 3 | `List<widget>`, `Grid<3, widget>` |
| A board, such as `Int[4][3]` | `Grid2D`, with a rule for `Game.board[Int][Int]` |
| Pieces on the squares of a board | `Scatter<Unit.x, Unit.y>`, over a `Grid2D` |
| Pieces anywhere | `PlacedAt<unit_at>`. The function returns a class with `x` and `y` |
| Pieces of a list in a list | `EveryIndex<PlacedAt<card_at, widget>>`. The function gets both positions |

## Layout and looks

| You want | Widget |
| --- | --- |
| Below, beside or on top of each other | `Column`, `Row`, `Layers` |
| A new line when the row is full | `Wrap<320, widgets...>`, also for the buttons or list elements inside |
| In the middle of the row | `Centered<Row<...>>` |
| A text before something | `Titled<"Gold ", widget>` |
| A box around something | `Boxed<Area{width: 300, padding: 12, radius: 10, color: white, border: black, shadow: 6}, widget>` |
| Shapes | `Square<Style{text: "X", color: red}>`, `Ring<Circle{radius: 20, width: 4}>`, `Filled<Rectangle{width: 90, height: 40}>`, `Polygon<corners, Stroke{}>`, `Disc<radius, Circle{}, widget>` |
| Other sizes and fonts | `WithSizes<Sizes{square: 40, gap: 2, font: 24, weight: bold, color: white, font_name: "fonts/map.ttf"}, widget>` |
| Larger or smaller | `Scaled<50, widget>`, in percent |
| A color from a function | `Tinted<f, widget>`, and `tint` as the color inside |
| Other buttons | `WithButtons<Buttons{color: orange, radius: 12, padding: 12}, widget>` |
| Other colors everywhere | `map to_theme: Game -> Theme<Colors{background: black, text: white}>` |

Colors with a name: `red`, `green`, `blue`, `yellow`, `orange`, `purple`, `black`, `white`, `gray`. All others are `Rgb{r: 47, g: 56, b: 73}`.

## Clicks and the mouse

| You want | Widget |
| --- | --- |
| A button for each value of a move | `ActionButtons<GameTake>`, or `LegalButtons<GameTake>` without those that aren't legal |
| A button with your text | `Button<"I am done", OnClick<GameEndTurn>>` |
| A target for each legal move, anywhere | `ActionSpotsAt<GameSail, place_at, widget>` |
| Anything as a button | `WithEvents<Framed<widget>, OnClick<GameWait>>` |
| No green borders, when all can be clicked | `Unmarked<widget>` |
| A panel that keeps clicks from the board | `InputBlocking<widget>` |
| Something beside the mouse | `WithTooltip<widget, tip>` |
| A map to zoom and drag | `Viewport<View{width: 600, height: 400}, widget>` |
| Something only its owner sees | `OwnerOnly<widget, for_others>` |

## Without a rule

A number or text shows as text, an enum as its name, a class as all of its fields, an array as a row, and a `Vector` as a column.
`HiddenInformation` shows only to its owner, and `Hidden` never.
