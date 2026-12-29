# The fuzz mode `audit` of this project. rlc finds it by the name of the file, because `tests` is an include folder. The
# function has to be a template: rlc fills in the game.
import guided
import entry.fuzzing

fun<G> fuzz_audit(G game, Vector<Byte> input, Int printed):
    if game is Game:
        walk(game, input, printed == PRINT_ACTIONS)
