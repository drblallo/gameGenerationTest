import invariants

# Decode arbitrary serialized actions, rejecting illegal choices.
fun decode_moves(Vector<Byte> input) -> Game:
    let g = play()
    check_state(g)
    let move : AnyGameAction
    let pos = 0
    while pos + 8 <= input.size() and !g.is_done():
        let start = pos
        if from_byte_vector(move, input, pos):
            if can apply(move, g):
                let before = g
                apply(move, g)
                check_transition(before, g)
        if pos == start:
            return g
    return g

fun fuzz(Vector<Byte> input):
    decode_moves(input)
