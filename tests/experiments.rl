import experiments

fun play_out(Vector<Int> amounts, Vector<AnyGameAction> moves) -> Game:
    let g = play()
    for amount in amounts:
        let take : GameTake
        take.amount.value = amount
        let any : AnyGameAction
        any = take
        assert(can apply(any, g), "The test game is legal")
        apply(any, g)
        moves.append(any)
    assert(g.is_done(), "The test game ends")
    return g

# One game: take two, one, one, two, one. The first player takes the last light.
fun main() -> Int:
    let amounts : Vector<Int>
    amounts.append(2)
    amounts.append(1)
    amounts.append(1)
    amounts.append(2)
    amounts.append(1)
    let moves : Vector<AnyGameAction>
    let g = play_out(amounts, moves)

    let first = experiment_first_player(g, moves)
    assert(first.labels.size() == 1 and first.labels.get(0) == "First player"s, "Who won")
    let length = experiment_length(g, moves)
    assert(length.values.size() == 1 and length.values.get(0) == 5.0, "How long it was")
    let made = experiment_moves(g, moves)
    assert(made.columns.size() == 5, "Every move counts")
    assert(made.columns.get(0) == 6 and made.rows.get(0) == 1, "Two of seven")
    assert(made.columns.get(4) == 0 and made.rows.get(4) == 0, "One of one")
    let grab = experiment_early_grab(g, moves)
    assert(grab.xs.get(0) == 3.0 and grab.ys.get(0) == 1.0, "Three early lights, and a win")
    return 0
