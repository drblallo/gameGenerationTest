import game
import experiment_types
import rng

# Questions about the game. Bots play thousands of games on the website, and it calls each function once per finished game.
# A function returns what it counted in that one game, and the website adds everything up. The type decides the chart.

# Does going first help?
# Try it with two expert bots, and then with two easy ones.
fun experiment_first_player(Game g, Vector<AnyGameAction> moves, Game start) -> Percentage:
    let result : Percentage
    if g.player.value == 0:
        result.add("First player"s)
    else:
        result.add("Second player"s)
    return result

# How long do games last?
fun experiment_length(Game g, Vector<AnyGameAction> moves) -> Distribution:
    let result : Distribution
    result.x_label = "Moves in a game"s
    result.add(moves.size())
    return result

# Which moves are made when?
# From left to right, one to seven lights were left. The upper row is taking one, and the lower row taking two.
fun experiment_moves(Game g, Vector<AnyGameAction> moves, Game start) -> Heatmap:
    let result : Heatmap
    result.width = 7
    result.height = 2
    let now = start
    let i = 0
    while i != moves.size():
        let move = moves.get(i)
        if move is GameTake:
            result.add(now.lights.value - 1, move.amount.value - 1)
        apply(moves.get(i), now)
        i = i + 1
    return result

# Does an early grab win?
# Each dot is the lights that the first player took in their first two turns, and whether they won (1) or lost (0).
fun experiment_early_grab(Game g, Vector<AnyGameAction> moves) -> Scatterplot:
    let result : Scatterplot
    result.x_label = "Lights in the first two turns"s
    result.y_label = "Won"s
    let taken = 0
    let i = 0
    # The first player makes moves 0 and 2.
    while i < moves.size() and i < 3:
        let move = moves.get(i)
        if move is GameTake:
            taken = taken + move.amount.value
        i = i + 2
    result.add(float(taken), float(int(g.player.value == 0)))
    return result

# One to three lights fewer
# Another start for the test games, to see whether the number of lights decides who wins. Real matches start as always.
fun configure_fewer_lights(RNG rng) -> Game:
    let g = play()
    g.lights.value = g.lights.value - rng.randint(1, 4)
    return g
