import game

fun fuzz(Vector<Byte> input):
    let g = play()
    let move : AnyGameAction
    parse_and_execute(g, move, input)
    assert(g.lights.value >= 0 and g.lights.value <= 7, "Light count")
    assert(g.is_done() == (g.lights.value == 0), "End condition")
    let one : Count
    assert(g.is_done() or can g.take(one), "Stuck game")
