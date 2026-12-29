---
name: rulebook-language
description: Write, read or debug Rulebook (.rl) code, the language of the rlc compiler. Use before writing or changing any .rl file, and for any error from rlc, such as "Could not find matching function". Covers action functions (act, frm, ctx, subaction), BInt, enums, the standard library, fast checks with the interpreter, and known traps. Not for widgets and layout in ui.rl, nor for running fuzzers or uploading a game.
---

# Rulebook, the language

Checked with Rulebook 0.6.1 (`pip show rl_language` or `rl_language_core` tells yours). If this text and the installed
compiler disagree, the compiler is right.

## Read more only when you need it

| You need | Open |
| --- | --- |
| Syntax: classes, enums, arrays, loops, text, alternatives | [references/syntax.md](references/syntax.md) |
| Lists, dictionaries, `BInt`, hidden values, listing legal moves | [references/stdlib.md](references/stdlib.md) |
| Phases, dice, drawing cards, moves with several parts, limits, replaying a game | [references/patterns.md](references/patterns.md) |
| The exact functions of any library module | `python scripts/stdlib.py collections.vector`, run from this folder. Without a name, it lists the modules |

## A game is a function that waits

`act` makes a function that stops at each `act` statement in it until somebody makes that move. The compiler turns it into a
class: `play()` returns a `Game`, moves are its methods, and `frm` variables are its fields.

```rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm lights : BInt<0, 8>
    frm player : BInt<0, 2>
    lights = 7
    while lights.value > 0:
        act take(BInt<1, 3> amount) { amount.value <= lights.value }
        lights.value = lights.value - amount.value
        if lights.value != 0:
            player.value = 1 - player.value

fun main() -> Int:
    let g = play()
    let two : BInt<1, 3>
    two.value = 2
    assert(can g.take(two), "taking two is legal")
    g.take(two)
    assert(g.lights.value == 5 and g.player.value == 1, "the turn passes")
    assert(!g.is_done(), "lights are left")
    return 0
```

- `{ ... }` after a move says when it is legal. Commas mean "and", and are checked from left to right. Write a rule only
  there, and ask with `can`. Making an illegal move stops the program.
- `frm` keeps a variable for after the next move. `let` is for one moment. A `frm` in a loop starts again each time around.
- `ctx` borrows a variable of the caller. `subaction*` runs another `act` inside of this one. See
  [phases](references/patterns.md#split-a-game-into-phases).
- `actions:` offers several moves at once, and `return` ends the game:

  ```
  actions:
      act draw_card()
          cards = cards + 1
      act stop() { cards > 0 }
          return
  ```

- `@classes` makes a type for each move, `GameTake` for `take`, and `AnyGameAction` for all of them. Put it right above
  `act play`.
- `play` can't loop with `for` around a move. Use `while`.

## Check after every small change

The interpreter needs no compiling and answers in a fraction of a second. It runs `main`, checks every precondition and
array index, and prints the calls that led to an error:

```bash
rlc tests/rules.rl -i src -i tests --interpret; echo $?
```

`-i` adds a folder for imports. The exit code is what `main` returns, so return 0 when all is well. To try something
unfamiliar, write a file of ten lines and interpret it. That is faster and safer than guessing.

Compile too before you call something done, since the interpreter and the compiler can report different mistakes.

## Traps

Each of these compiles, or fails with a message that doesn't say why.

1. **Every argument is passed by reference, numbers too.** A function that changes its argument changes the caller's
   variable. The same goes for the argument of a move: changing `amount` in `play` changes the recorded move, and then the
   game can't be replayed. Copy first with `let left = amount.value`. A `for x in list` variable is a reference as well,
   while `let x = list.get(0)` is a copy.
2. **The upper end of a `BInt` is left out.** `BInt<0, 8>` is 0 to 7. It starts at its lower end.
3. **`BInt` limits are only kept sometimes.** `b = 9` and `b + 9` stop at the largest value without telling you.
   `b.value = 9` isn't checked at all, and neither is `b = other` when `other` has different limits. Check the number
   yourself first, and in `check` of the fuzzer.
4. **A move doesn't take a plain number for a `BInt`.** Make a variable, set it, and pass that, as `two` above.
5. **Check an index before you use it.** `{ i < 3, board[i] == 0 }` is right. The other way around it reads outside of the
   board. An index has to be an `Int`: `board[i.value]`.
6. **Compare enums with `.value`**, as in `card.suit.value == Suit::hearts.value`. `==` needs a method `equal` in the enum.
7. **`"text"` isn't a `String`.** Write `"text"s`, and `to_string(3)` to join a number to it.
8. **Name the `ctx` values twice:** `subaction*(gold) sale = auction(gold)`. Without the first, the moves of the phase
   miss an argument for whoever calls them.
9. **An `init` of your own has to call `init()` on the fields it doesn't set**, such as `self.cards.init()`.
10. **Loops have to end.** If players can repeat a move for ever, such as offering a trade, count and limit it.
11. **Luck is a move**, never `RNG` in the rules. See [luck](references/patterns.md#luck-is-a-move).

12. **Never name a function `can_X` if there is an `act X`** with the same arguments. For `act torch(ctx Board b)`, the compiler
    makes its own `can_torch(Board)`, which answers `can torch(b)`. Yours replaces it without an error: the interpreter still
    gives the right answer, the compiled game a wrong one, and `-g`, which the fuzzers use, crashes the compiler. Call it
    `torch_ready`.

There is no `elif`, `+=`, `pass` or `x if y else z`. Write `else if`, `x = x + 1`, a condition the other way around, and a
normal `if`. Not every keyword is obvious: `actions`, `type`, `ref`, `of`, `gen`, `req`, `enable` and `system` can't be names.

## What an error means

| Message | Likely cause |
| --- | --- |
| `Could not find matching function take(Game,Int)` | A type is a little different. Compare with the `Candidate:` lines below it. Often a number for a `BInt`, a literal for a `String`, or `2.0 * 3` in place of `2.0 * 3.0` |
| The same, and the candidate has `ctx` | Trap 8 |
| `Could not find matching function equal(Color,Color)` | Trap 6 |
| `Could not find matching function not(Int)` | `!x == 3` means `(!x) == 3`. Write `x != 3` or `!(x == 3)` |
| `Could not find matching function enumerate` or `apply` | `import action` is missing |
| `Could not find matching function range(Int)` | `import range` is missing |
| `Could not find matching function init(Int[4])` | Arrays have no `init`. Their numbers start at 0, or set them in a loop |
| `Could not find matching function append_all(BoundedVector` | Only `Vector` has it. Append one by one |
| `For loop argument expression of type Int[2] has no method size()` | `for` doesn't take an array or `[1, 2]`. Use `to_vector([1, 2])`, or count with `range` |
| `Segmentation fault` of `rlc` with `-g` | Trap 12 |
| `No known type named AnyGameAction` | `@classes` is missing |
| `Unexpected token: 'KeywordActions', expected 'Identifier'` | A keyword is used as a name |
| `empty expression` | Something like `+=` or `pass`, which doesn't exist |
| `declared as a local variable, but it is used in different actions` | Write `frm` in place of `let` |
| `internal error: this value was not computed by the interpreter` | Often the same missing `frm`. Compile the file, and the message says so |
| `Multiple definitions of actions with same name but different argument types` | Two moves share a name. Rename one |
| `this value is used before it is initialized`, inside the library | Trap 9 |
| `function take called without respecting precondition` | An illegal move was made. Ask `can` first |

Fix the first error, then run again. Those after it are often only its echo.
