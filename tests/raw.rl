import invariants

# Decode arbitrary serialized actions, rejecting illegal choices.
fun decode_moves(Vector<Byte> input) -> Game:
    return decode_moves(input, play())

fun decode_moves(Vector<Byte> input, Game start_game) -> Game:
    let trace : Trace<AnyGameAction>
    return decode_moves(input, start_game, trace)

fun decode_moves(Vector<Byte> input, Game initial, Trace<AnyGameAction> trace) -> Game:
    let g = initial
    check_state(g)
    let move : AnyGameAction
    let pos = 0
    while pos + 8 <= input.size() and !g.is_done():
        let start = pos
        if from_byte_vector(move, input, pos):
            if can apply(move, g):
                let before = g
                trace.record(g, move)
                apply(move, g)
                check_transition(before, g)
        if pos == start:
            return g
    return g
