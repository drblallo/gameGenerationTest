import game
import algorithms.equal
import serialization.to_byte_vector

# The website stores moves as bytes. They have to survive that, also when the bytes end too early.
fun check_bytes():
    let kind : AnyGameAction
    let all_moves = enumerate(kind)
    let encoded : Vector<Byte>
    append_to_byte_vector(all_moves.get(1), encoded)
    let decoded = parse_actions(kind, encoded)
    assert(decoded.size() == 1 and equal(decoded.get(0), all_moves.get(1)), "Take two, as bytes")
    let short : Vector<Byte>
    short.append(encoded.get(0))
    assert(parse_actions(kind, short).size() == 0, "Truncated move")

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
    check_bytes()
    return 0
