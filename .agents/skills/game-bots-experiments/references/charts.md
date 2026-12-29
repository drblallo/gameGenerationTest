# Fill in each chart

`import experiment_types` gives the types. They are in [tools/site/experiment_types.rl](../../../../tools/site/experiment_types.rl),
which `check` uses here. The website has its own copy, so don't put them into `src/`.

```rl
# game.rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm acting = 0
    frm points : Int[2]
    frm turn = 0
    while turn < 6:
        act place(BInt<0, 3> column, BInt<0, 3> row)
        points[acting] = points[acting] + column.value
        acting = 1 - acting
        turn = turn + 1
```

```rl
# experiments.rl
import game
import experiment_types

# Wins by seat
# How often each seat wins. With equal bots, about half each is fair.
fun experiment_seats(Game g, Vector<AnyGameAction> moves) -> Percentage:
    let result : Percentage
    if g.points[0] == g.points[1]:
        result.add("Tie"s)
    else if g.points[0] > g.points[1]:
        result.add("First player"s)
    else:
        result.add("Second player"s)
    return result

# Points of a player
# Every game counts twice, once for each player.
fun experiment_points(Game g, Vector<AnyGameAction> moves) -> Distribution:
    let result : Distribution
    result.x_label = "Points at the end"s
    result.unit = "players"s
    result.add(g.points[0])
    result.add(g.points[1])
    return result

# Squares that are used
# How often a piece is placed on each square.
fun experiment_squares(Game g, Vector<AnyGameAction> moves) -> Heatmap:
    let result : Heatmap
    result.width = 3
    result.height = 3
    let i = 0
    while i != moves.size():
        let move = moves.get(i)
        if move is GamePlace:
            result.add(move.column.value, move.row.value)
        i = i + 1
    return result

# The columns of a map
# Where players place pieces, on the picture of the board.
fun experiment_map(Game g, Vector<AnyGameAction> moves) -> PictureHeatmap:
    let result : PictureHeatmap
    result.picture = "map.webp"s
    result.width = 300
    result.height = 100
    result.radius = 40
    result.place(50, 50, "West"s)
    result.place(150, 50, "Middle"s)
    result.place(250, 50, "East"s)
    let i = 0
    while i != moves.size():
        let move = moves.get(i)
        if move is GamePlace:
            result.add(50 + (move.column.value * 100), 50)
        i = i + 1
    return result

# Points of both players
# Each dot is a game. Dots on a line from top left to bottom right would mean that one takes from the other.
fun experiment_both(Game g, Vector<AnyGameAction> moves) -> Scatterplot:
    let result : Scatterplot
    result.x_label = "First player"s
    result.y_label = "Second player"s
    result.add(float(g.points[0]), float(g.points[1]))
    return result

# Win rate by first column
# How often a player wins, by the column of their first piece.
fun experiment_first_column(Game g, Vector<AnyGameAction> moves) -> WinRate:
    let result : WinRate
    let player = 0
    while player != 2:
        let move = moves.get(player)
        if move is GamePlace:
            let name = "Column "s + to_string(move.column.value + 1)
            if g.points[0] == g.points[1]:
                result.add(name, 0.5)
            else:
                result.add(name, g.points[player] > g.points[1 - player])
        player = player + 1
    return result

# Points after each turn
# The average of all games. A gap that grows means that whoever leads stays ahead.
fun experiment_race(Game g, Vector<AnyGameAction> moves, Game start) -> Lines:
    let result : Lines
    result.x_label = "Turn"s
    result.y_label = "Points"s
    let now = start
    let i = 0
    while i != moves.size():
        apply(moves.get(i), now)
        i = i + 1
        result.add("First player"s, i, now.points[0])
        result.add("Second player"s, i, now.points[1])
    return result
```

Test the numbers of one game that you know:

```rl
import experiments

fun main() -> Int:
    let g = play()
    let moves : Vector<AnyGameAction>
    let turn = 0
    while turn != 6:
        let place : GamePlace
        place.column.value = 2 * (1 - (turn % 2))      # the first player always takes column 2
        let any : AnyGameAction
        any = place
        apply(any, g)
        moves.append(any)
        turn = turn + 1
    assert(experiment_seats(g, moves).labels.get(0) == "First player"s, "6 to 0")
    assert(experiment_points(g, moves).values.get(0) == 6.0, "6 points")
    assert(experiment_squares(g, moves).columns.size() == 6, "six pieces")
    assert(experiment_map(g, moves).xs.size() == 9, "three names and six pieces")
    assert(experiment_both(g, moves).ys.get(0) == 0.0, "0 points")
    let rate = experiment_first_column(g, moves)
    assert(rate.wins.get(0) == 1.0 and rate.wins.get(1) == 0.0, "both players count")
    assert(experiment_race(g, moves, play()).ys.get(0) == 2.0, "2 after one turn")
    return 0
```

| Type | Know this |
| --- | --- |
| `Percentage` | `add("Red"s, 2.5)` adds more than one. Beyond 7 parts, the smallest become "Other". No negative numbers |
| `Distribution` | Set `x_label` |
| `Heatmap` | Set `width` and `height`, up to 50 each. `result.cells = HeatmapCells::hexes` has corners at the top, and `flat_hexes` edges. There is also `triangles`. `leave_out(column, row)` says that there is no cell |
| `PictureHeatmap` | `width` and `height` are the size that `src/ui.rl` draws the picture with, and both can use the same functions for places. Call `place` for **every** spot in every game, and `add` with the same `x` and `y`. A `radius` of about half the distance between neighbours looks good. One picture for each experiment |
| `Scatterplot` | Two `Float`. Set both labels |
| `WinRate` | Add **everybody** who made the choice, also those who lost, or each choice wins 100%. Add the others under a name such as "Never bought it". For a shared win, add 0.5. Beyond 20 choices, the rarest become "Other" |
| `Lines` | One value for each line and step, in every game. Up to 6 lines. Use the same names in all experiments, so that they keep their colors |

`Heatmap` and `PictureHeatmap` can count below zero, as in `result.add(column, row, -2.0)`. Then they show the average of a game. `unit` says what is
counted, such as `"turns"s`. A label can have 40 characters, a unit 20, and the name of an axis 60.
