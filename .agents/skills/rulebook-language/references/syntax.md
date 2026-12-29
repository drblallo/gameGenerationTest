# Syntax

Blocks are indented, as in Python, and types come before names. Every block marked `rl` here is a whole program that ran.

## Functions, variables, conditions and loops

```rl
import collections.vector
import range

const LIMIT = 3

# `-> TYPE` is left out when nothing is returned.
fun largest(Vector<Int> values) -> Int { values.size() > 0 }:
    let best = values.get(0)
    for value in values:
        if value > best:
            best = value
        else if value == best:
            best = value
    return best

fun main() -> Int:
    let values : Vector<Int>       # an empty list
    let i = 0                      # an Int
    while true:
        i = i + 1
        if i == 2:
            continue
        if i > LIMIT:
            break
        values.append(i)
    for n in range(2):             # 0 and 1
        values.append(n)
    assert(values.size() == 4 and largest(values) == 3, "1, 3, 0, 1")
    assert(!(i == 3) or false, "and, or and ! are the only logic")
    assert(7 / 2 == 3 and 7 % 2 == 1, "whole numbers")
    assert(int(2.7) == 2 and float(3) == 3.0 and int(true) == 1, "convert by hand")
    return 0
```

- `Int` is a 64-bit whole number and `Float` has decimals. They don't mix, so write `2.0 * float(n)`.
- A remainder can be negative: `(0 - 1) % 3` is -1.
- A function can have conditions in `{}`, like a move.
- A `const` is a number, or what a function without arguments returns. For a table, write that function.
- `import folder.file` looks beside the file, in every `-i` folder and in the library. All names of that file are then there.
  Names that start with `_` stay private to their file.

## Classes and references

```rl
cls Unit:
    Int health
    Int x

    fun hurt(Int amount):
        self.health = self.health - amount

fun heal(Unit unit):
    unit.health = unit.health + 10      # changes the caller's unit

cls Army:
    Unit[2] units

    fun first() -> ref Unit:            # the unit itself, not a copy
        return self.units[0]

fun main() -> Int:
    let army : Army                     # every number starts at 0
    let copy = army.units[0]
    copy.health = 50
    assert(army.units[0].health == 0, "let copies")
    ref unit = army.units[0]
    unit.health = 5
    unit.hurt(1)
    heal(army.first())
    assert(army.units[0].health == 14, "ref is the unit itself")
    return 0
```

- `=` copies everything, also lists and whole games. So `let copy = game` is a safe way to try a move.
- There is no `Unit{health: 5}` in normal code. Declare it, and set the fields.
- To start with other values, write `fun init():`. It then has to take care of **all** fields: set the numbers, and call
  `self.list.init()` on the rest.
- After a list grows, a `ref` to one of its elements may be invalid. Get it again.

## Arrays

`Int[3] row` has three numbers. In `BInt<0, 3>[4][2] board` the last size comes first when you read it:
`board[row][column]`, with 2 rows of 4. `for` doesn't go through an array: use `for i in range(3)` and `row[i]`.

```rl
import bounded_arg

fun main() -> Int:
    let board : BInt<0, 3>[4][2]
    board[1][3].value = 2
    let copy = board
    copy[1][3].value = 1
    assert(board[1][3].value == 2, "arrays are copied too")
    let primes = [2, 3, 5]
    assert(primes[2] == 5, "a list of values")
    return 0
```

## Enums that carry data

```rl
import action
import enum_utils

enum Card:
    guard:
        Int cost = 1
        String title = "Guard"s
    wizard:
        Int cost = 3
        String title = "Wizard"s

fun main() -> Int:
    let card : Card                                  # the first one, guard
    card = Card::wizard
    assert(card.value == Card::wizard.value, "compare by .value")
    assert(card.cost() == 3 and card.title() == "Wizard"s, "read with ()")
    let total = 0
    for each in range(card):                         # every member
        total = total + each.cost()
    assert(total == 4, "one and three")
    from_int(card, 0)                                # the member at a position
    assert(card.value == 0 and to_string(card) == "guard"s, "its name")
    return 0
```

## One of several types

```rl
cls Door:
    Bool open

fun main() -> Int:
    let thing : Int | Door       # starts as the first type
    let door : Door
    door.open = true
    thing = door
    if thing is Door:
        assert(thing.open, "inside of the `if` it is a Door")
        return 0
    return 1
```

`AnyGameAction` is such a type. `if move is GameTake:` gives access to `move.amount`.

## Text

```rl
import string
import serialization.print

fun main() -> Int:
    let line = "Player "s + to_string(2)
    line.append(" wins"s)
    assert(line == "Player 2 wins"s, "joined")
    print(line)                  # any value can be printed, also a whole game
    return 0
```

## Beyond games

Templates, traits, compile-time functions, reflection, `map` and format strings exist, and rules rarely need them. The
[language reference](https://github.com/drblallo/rlc/blob/b13ab59be73b4d57e79dad3f8661308250ce2a41/docs/sphinx_doc/language-reference.md)
is long, so search it for the section. One of its enum examples uses `==` without defining it, which doesn't compile.
