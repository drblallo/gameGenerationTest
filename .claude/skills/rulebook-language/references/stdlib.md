# The parts of the library that games use

These are the ones to know. For everything a module has, run `python scripts/stdlib.py NAME` in the folder of this skill.
Look there before you write a helper of your own.

| Import | What it has |
| --- | --- |
| `bounded_arg` | `BInt<min, max>`, `LinearlyDistributedInt<min, max>` |
| `collections.vector` | `Vector<T>`, `BoundedVector<T, max>`, `to_vector([1, 2])` |
| `collections.dictionary` | `Dict<Key, Value>`: `insert`, `get`, `contains`, `remove`, `keys`, `values`, `size` |
| `hidden` | `Hidden<T>`, `HiddenInformation<T>` |
| `action` | `apply`, `enumerate`, `equal`, `print`, reading moves from text and bytes. It imports `bounded_arg` and `Vector` too |
| `enum_utils` | `range(member)`, `from_int` |
| `range` | `for i in range(3)` |
| `string` | `String`, `to_string`, `join` |
| `math.numeric` | `min`, `max`, `abs`, `sqrt` |
| `algorithms.equal` | `equal(a, b)` for any two values of one type, also whole games |

`rng` has random numbers. Rules must not use it, because a game has to give the same result when its moves are played again.

## BInt

```rl
import bounded_arg

fun main() -> Int:
    let a : BInt<1, 4>
    assert(a.value == 1, "starts at the lower end")
    a = 9
    assert(a == 3, "a plain number is cut to fit")
    assert(a > 2 and (a + 5) == 3, "compare and add with numbers. Sums are cut too")
    a.value = a.value - 1
    assert(a.value == 2, "exact, but nobody checks the limits")
    return 0
```

Use a `BInt` for every argument of a move, so that all moves can be listed, and for the state where the limits are known. An
argument can also be a `Bool`, an enum, or a class made of these. With a plain `Int`, moves can't be listed, so bots,
buttons and most tests don't work.

Two `BInt` with different limits can't be compared with `==`. Compare their `.value`.

Training doesn't observe an `Int` or a `Vector`, and warns about it. `BInt` is for choices, `LinearlyDistributedInt` for
quantities such as health, and `BoundedVector` for lists.

## Lists

```rl
import collections.vector

fun main() -> Int:
    let hand : BoundedVector<Int, 3>
    assert(hand.append(5) and hand.append(6) and hand.append(7), "there is room")
    assert(!hand.append(8), "full: nothing is added, and it returns false")
    hand.erase(0)                       # the others move up
    assert(hand.get(0) == 6 and hand.size() == 2, "6 and 7")
    hand.get(0) = 9                     # get returns the element itself
    let last = hand.pop()               # removes the last one
    assert(last == 7 and hand.back() == 9 and !hand.empty(), "9 is left")
    return 0
```

`Vector<T>` has the same functions without a limit. Only it has `append_all`, and a `BoundedVector` doesn't. Reading outside of a list, or `pop` on an empty one,
stops the program.

## Hidden values

| Type | Who observes it | Use it for |
| --- | --- | --- |
| `Hidden<T>` | nobody | The order of a deck |
| `HiddenInformation<T>` | the player in `owner`, or everybody if that is -1 | A card in a hand |

Both keep the value in `.value`. `HiddenInformation` has `set_visible_by_player(n)` and `set_visible_by_all()`. Set the owner
yourself: it starts at 0 without that, which is the first player.

They hide a value from what a trained player observes. They don't hide it from a function that reads `.value`, from `print`, from
a bot, or from the list of moves made. A public field that is calculated from a secret gives it away too.

## Moves as values

```rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm total = 0
    while total < 4:
        actions:
            act add(BInt<1, 4> amount) { total + amount.value <= 4 }
                total = total + amount.value
            act double() { total > 0, total < 3 }
                total = total * 2

fun main() -> Int:
    let g = play()
    let any : AnyGameAction
    let legal = 0
    for move in enumerate(any):          # every move there is, legal or not
        if can apply(move, g):
            legal = legal + 1
    assert(legal == 3, "add 1, 2 or 3")

    let add : GameAdd                    # one move, built by hand
    add.amount.value = 2
    any = add
    assert(can apply(any, g), "legal")
    apply(any, g)
    if any is GameAdd:
        assert(any.amount.value == 2, "what was played")
    assert(g.total == 2, "played")
    return 0
```

`print(move)` writes a move as text, such as `add {amount: 2}`.
