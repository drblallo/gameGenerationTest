import guided

fun main() -> Int:
    let input : Vector<Byte>
    assert(walk(play(), input, false).lights.value == 7, "Empty input")
    input.append(byte(1))
    assert(walk(play(), input, false).lights.value == 5, "Select the second move")
    assert(walk(after_setup(), input, false).lights.value == 4, "Continue from setup")
    input.append(byte(1))
    input.append(byte(1))
    input.append(byte(1))
    let final = walk(play(), input, false)
    assert(final.is_done() and final.player.value == 1, "Play to the end")

    # The website stores moves as bytes. They have to survive that, also when the bytes end too early.
    let kind : AnyGameAction
    let all_moves = enumerate(kind)
    let encoded : Vector<Byte>
    append_to_byte_vector(all_moves.get(1), encoded)
    let decoded = parse_actions(kind, encoded)
    assert(decoded.size() == 1 and equal(decoded.get(0), all_moves.get(1)), "Take two, as bytes")
    let short : Vector<Byte>
    short.append(encoded.get(0))
    assert(parse_actions(kind, short).size() == 0, "Truncated move")
    return 0
