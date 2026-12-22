import training

fun main() -> Int:
    let g = play()
    assert(get_num_players() == 2, "Two players")
    assert(get_current_player(g) == 0, "Opening seat")
    assert(score(g, 0) == 0.0 and score(g, 1) == 0.0, "No opening reward")
    let one : Count
    let two : Count
    two.value = 2
    g.take(two)
    assert(get_current_player(g) == 1, "Seat changes")
    g.take(two)
    g.take(two)
    g.take(one)
    assert(get_current_player(g) == -4, "Finished")
    assert(score(g, 0) == -1.0 and score(g, 1) == 1.0, "Second player won")
    let other = play()
    while !other.is_done():
        other.take(one)
    assert(score(other, 0) == 1.0 and score(other, 1) == -1.0, "First player won")
    return 0
