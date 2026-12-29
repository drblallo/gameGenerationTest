import invariants
import action
import algorithms.equal
import serialization.print

# Every move that the rules allow must be in the list for this phase, and no other.
fun check_moves(Game g, Vector<AnyGameAction> legal):
    let action_type : AnyGameAction
    let count = 0
    for move in enumerate(action_type):
        if can apply(move, g):
            count = count + 1
            let found = false
            for candidate in legal:
                if equal(move, candidate):
                    found = true
            assert(found, "Legal action missing from group")
    assert(count == legal.size(), "Unexpected legal action count")

# Plays the legal moves that the bytes pick, like the mode `legal`, and also checks the list of moves and each transition.
fun walk(Game start, Vector<Byte> input, Bool printed) -> Game:
    let g = start
    let cache : ActionGroupCache<ResumptionGameAction, AnyGameAction>
    let position = 0
    check(g)
    while true:
        ref choices = cache.get(g.resume_index)
        let legal : Vector<AnyGameAction>
        for move in choices:
            if can apply(move, g):
                legal.append(move)
        check_moves(g, legal)
        if g.is_done():
            assert(legal.size() == 0, "Move after game over")
            return g
        assert(legal.size() != 0, "No legal moves")
        if position >= input.size():
            return g
        ref move = legal.get(parse_choice(legal.size(), input, position))
        if printed:
            print(move)
        let before = g
        apply(move, g)
        check(g)
        check_transition(before, g)
    return g
