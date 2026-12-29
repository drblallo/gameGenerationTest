import game

# What must be true during the whole game. The fuzz modes of Rulebook call `check` at the start and after each move.
fun check(Game g):
    assert(g.lights.value >= 0 and g.lights.value <= 7, "Light count")
    assert(g.is_done() == (g.lights.value == 0), "End condition")
    let one : Count
    assert(g.is_done() or can g.take(one), "Stuck game")

# The second starting position, for `fuzz-setup`, e.g. after dealing the cards.
fun after_setup() -> Game:
    let g = play()
    let one : Count
    g.take(one)
    return g
