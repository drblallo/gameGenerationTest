import invariants

# Use the action tag and every argument, even when display names coincide.
fun same_move(AnyGameAction a, AnyGameAction b) -> Bool:
    let left = as_byte_vector(a)
    let right = as_byte_vector(b)
    if left.size() != right.size():
        return false
    let i = 0
    while i < left.size():
        if left.get(i) != right.get(i):
            return false
        i = i + 1
    return true

# Compare the actual sets, independent of how each table orders moves.
fun check_moves(Game g, Vector<AnyGameAction> legal):
    let action_type : AnyGameAction
    let all_moves = enumerate(action_type)
    let count = 0
    for move in all_moves:
        if can apply(move, g):
            count = count + 1
            let found = false
            for candidate in legal:
                if same_move(move, candidate):
                    found = true
            assert(found, "Legal action missing from group")
    assert(count == legal.size(), "Unexpected legal action count")

fun walk(Vector<Byte> input, Bool audit) -> Game:
    let trace : Trace<AnyGameAction>
    return walk(input, audit, trace)

fun walk(Vector<Byte> input, Bool audit, Trace<AnyGameAction> trace) -> Game:
    let g = play()
    let cache : ActionGroupCache<ResumptionGameAction, AnyGameAction>
    let pos = 0
    check_state(g)
    while true:
        ref choices = cache.get(g.resume_index)
        let legal : Vector<AnyGameAction>
        for move in choices:
            if can apply(move, g):
                legal.append(move)
        if audit:
            check_moves(g, legal)
        if g.is_done():
            assert(legal.size() == 0, "Move after game over")
            return g
        assert(legal.size() != 0, "No legal moves")
        # A byte per turn for small games. Larger groups need more bits.
        let index = 0
        let capacity = 1
        while capacity < legal.size() or capacity == 1:
            if pos == input.size():
                return g
            let digit = int(input.get(pos))
            if digit < 0:
                digit = digit + 256
            index = index + digit * capacity
            pos = pos + 1
            capacity = capacity * 256
        let before = g
        ref move = legal.get(index % legal.size())
        trace.record(g, move)
        apply(move, g)
        check_transition(before, g)
    return g
