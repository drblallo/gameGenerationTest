import guided
import raw

fun main() -> Int:
    let input : Vector<Byte>
    assert(decode_moves(input).lights.value == 7, "Empty input")
    input.append(byte(1))
    assert(decode_moves(input).lights.value == 7, "Truncated action")
    assert(walk(input, false).lights.value == 5, "Select the second move")
    input.append(byte(1))
    input.append(byte(1))
    input.append(byte(1))
    let final = walk(input, true)
    assert(final.is_done() and final.player.value == 1, "Audit through terminal")
    let kind : AnyGameAction
    let all_moves = enumerate(kind)
    let encoded : Vector<Byte>
    let move : AnyGameAction
    move = all_moves.get(1)
    append_to_byte_vector(move, encoded)
    assert(decode_moves(encoded).lights.value == 5, "Serialized take two")
    assert(decode_moves(encoded, after_setup()).lights.value == 4, "Replay from setup")
    return 0
