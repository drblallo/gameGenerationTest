# The fuzz mode `setup` of this project: the mode `legal` of Rulebook, from the position of `after_setup`. rlc finds it by the
# name of the file, because `tests` is an include folder. The function has to be a template: rlc fills in the types.
import invariants
import entry.fuzz_legal

fun<G, A, Groups> fuzz_setup(G game, A any, Groups groups, Vector<Byte> input, Int printed):
    if game is Game:
        fuzz_legal(after_setup(), any, groups, input, printed)
