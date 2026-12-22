import guided
import raw

fun replay(Vector<Byte> input, Bool raw, Bool audit) -> Trace<AnyGameAction>:
    let trace : Trace<AnyGameAction>
    trace.enabled = true
    if raw:
        trace.finished = decode_moves(input, play(), trace).is_done()
    else:
        trace.finished = walk(input, audit, trace).is_done()
    return trace
