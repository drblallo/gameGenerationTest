import game

# Game-specific checks shared by every fuzz driver.
fun check_state(Game g):
    assert(g.lights.value >= 0 and g.lights.value <= 7, "Light count")
    assert(g.is_done() == (g.lights.value == 0), "End condition")
    let one : Count
    assert(g.is_done() or can g.take(one), "Stuck game")

fun check_transition(Game before, Game after):
    let taken = before.lights.value - after.lights.value
    assert(taken == 1 or taken == 2, "Wrong number taken")
    if after.is_done():
        assert(after.player.value == before.player.value, "Winner changed")
    else:
        assert(after.player.value != before.player.value, "Turn did not pass")
    check_state(after)

# Override this for a second starting position, e.g. after dealing the cards.
fun after_setup() -> Game:
    let g = play()
    let one : Count
    g.take(one)
    return g

# Only the reporting pass retains the actions. Normal fuzzing skips the copies.
cls<A> Trace:
    Bool enabled
    Vector<A> moves
    Vector<Int> phases
    Bool finished

    fun record(Game g, A move):
        if self.enabled:
            self.phases.append(g.resume_index)
            self.moves.append(move)
