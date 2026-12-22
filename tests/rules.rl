import game

fun main() -> Int:
    let one : Count
    let two : Count
    two.value = 2
    let g = play()
    assert(g.lights.value == 7 and g.player.value == 0, "Opening")
    g.take(two)
    assert(g.lights.value == 5 and g.player.value == 1, "Turn passes")
    g.take(two)
    g.take(two)
    assert(!(can g.take(two)), "Cannot take more than remain")
    assert(can g.take(one), "Last light must be playable")
    g.take(one)
    assert(g.is_done() and g.player.value == 1, "Second player wins")
    assert(!(can g.take(one)), "No moves after winning")
    let other = play()
    while !other.is_done():
        other.take(one)
    assert(other.player.value == 0, "Seven singles win for the starter")
    return 0
