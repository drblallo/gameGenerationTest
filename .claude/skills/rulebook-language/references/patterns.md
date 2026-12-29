# Patterns for games

Copy the smallest one that fits. Each block is a whole program that ran, so you can change it and run it again.

- [Split a game into phases](#split-a-game-into-phases)
- [Luck is a move](#luck-is-a-move)
- [Draw cards that others can't see](#draw-cards-that-others-cant-see)
- [A move with several parts](#a-move-with-several-parts)
- [Something optional, with a limit](#something-optional-with-a-limit)
- [Play whole games, and replay them](#play-whole-games-and-replay-them)

## Split a game into phases

Each phase is an `act` of its own. It borrows what it changes with `ctx`, and its moves become moves of the game.

```rl
import action
import bounded_arg

act auction(ctx Int gold, ctx Int player) -> Auction:
    frm bid : BInt<0, 11>
    act raise_bid(BInt<1, 11> to) { to.value > bid.value, to.value <= gold }
    bid.value = to.value
    gold = gold - bid.value
    player = 1 - player

@classes
act play() -> Game:
    frm gold = 10
    frm player = 0
    frm round = 0
    while round < 2:
        subaction*(gold, player) sale = auction(gold, player)
        round = round + 1

fun main() -> Int:
    let g = play()
    let bid : BInt<1, 11>
    bid.value = 4
    g.raise_bid(bid)
    assert(g.gold == 6 and g.player == 1 and g.sale.bid.value == 0, "the second auction began")
    bid.value = 7
    assert(!(can g.raise_bid(bid)), "more than there is")
    bid.value = 6
    g.raise_bid(bid)
    assert(g.gold == 0 and g.is_done(), "over")
    return 0
```

- Name the `ctx` values twice: after `subaction*` and in the call.
- `g.sale` is the phase, with its `frm` variables. `g.sale.is_done()` says whether it is over.
- A phase can have phases of its own, in the same way.
- Keep what several phases need in `play`, and what one phase needs inside of it.
- If a field tells the screen what to ask, such as `asked`, set it at the start of every phase and after the last one.

## Luck is a move

Dice, shuffles and draws are moves that no player makes. A function `get_current_player` answers -1 while the game waits for one,
and then each legal move is equally likely.

```rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm acting = -1
    act roll(BInt<1, 7> die)
    frm steps = die.value
    acting = 0
    act walk(Bool forward)
    if !forward:
        steps = 0 - steps

fun get_current_player(Game g) -> Int:
    if g.is_done():
        return -4
    return g.acting

fun main() -> Int:
    let g = play()
    assert(get_current_player(g) == -1, "luck")
    let die : BInt<1, 7>
    die.value = 5
    g.roll(die)
    assert(get_current_player(g) == 0, "a player")
    g.walk(false)
    assert(g.steps == -5 and get_current_player(g) == -4, "over")
    return 0
```

- Set `acting` **before** the move it is about.
- Two dice are two rolls. One roll of 2 to 12 would make every sum equally likely.
- For other chances, let luck choose among equal parts: `BInt<0, 4>`, and only 0 is a hit, is one in four.
- A test can choose the roll, so test every result that matters.

## Draw cards that others can't see

Don't shuffle. Let luck pick a position in the deck when a card is drawn. That is one move for each card, and just as fair.

```rl
import action
import bounded_arg
import collections.vector
import hidden

const DECK = 6
const HAND = 2

fun full_deck() -> BoundedVector<Int, 6>:
    let deck : BoundedVector<Int, 6>
    let card = 0
    while card != DECK:
        deck.append(card + 1)
        card = card + 1
    return deck

act deal(ctx Hidden<BoundedVector<Int, 6>> deck, ctx HiddenInformation<Int>[2][2] hands) -> Deal:
    frm dealt = 0
    while dealt < HAND * 2:
        act draw(BInt<0, 6> index) { index.value < deck.value.size() }
        ref card = hands[dealt % 2][dealt / 2]
        card.value = deck.value.get(index.value)
        card.set_visible_by_player(dealt % 2)
        deck.value.erase(index.value)
        dealt = dealt + 1

@classes
act play() -> Game:
    frm deck : Hidden<BoundedVector<Int, 6>>
    deck.value = full_deck()
    frm hands : HiddenInformation<Int>[2][2]
    subaction*(deck, hands) dealing = deal(deck, hands)
    act done()

fun main() -> Int:
    let g = play()
    let last : BInt<0, 6>
    last.value = 5
    g.draw(last)
    assert(!(can g.draw(last)), "only five cards are left")
    let first : BInt<0, 6>
    g.draw(first)
    g.draw(first)
    g.draw(first)
    assert(g.hands[0][0].value == 6 and g.hands[0][0].owner == 0, "player 0 has the 6")
    assert(g.hands[1][0].value == 1 and g.hands[1][0].owner == 1, "player 1 has the 1")
    assert(g.dealing.is_done() and g.deck.value.size() == 2, "two are left")
    return 0
```

This keeps cards secret from trained players only. The screen and the bots have to do their part.

## A move with several parts

Buttons can offer one choice for each move. Put combinations that belong together into an enum with data:

```rl
import action
import bounded_arg

enum Deal:
    one_for_one:
        Int gives = 1
        Int wants = 1
    two_for_one:
        Int gives = 2
        Int wants = 1

@classes
act play() -> Game:
    frm clay = 1
    frm tin = 0
    act trade(Deal deal) { deal.gives() <= clay }
    clay = clay - deal.gives()
    tin = tin + deal.wants()

fun main() -> Int:
    let g = play()
    assert(can g.trade(Deal::one_for_one), "one clay is enough")
    assert(!(can g.trade(Deal::two_for_one)), "but not for two")
    g.trade(Deal::one_for_one)
    assert(g.clay == 0 and g.tin == 1, "traded")
    return 0
```

If the parts don't belong together, ask one after the other: `act choose_unit(frm BInt<0, 4> unit)`, and then
`act shoot(BInt<0, 4> target) { ... }`. The `frm` keeps the first answer. On a board, one move with a row and a column is fine.

## Something optional, with a limit

Let players do something as often as they like only up to a number, or random games may never end:

```rl
import action

const MOST = 3

@classes
act play() -> Game:
    frm offers = 0
    frm turn = 0
    while turn < 2:
        offers = 0
        frm over = false
        while !over:
            actions:
                act offer() { offers < MOST }
                    offers = offers + 1
                act end_turn()
                    over = true
        turn = turn + 1

fun main() -> Int:
    let g = play()
    g.offer()
    g.offer()
    g.offer()
    assert(!(can g.offer()) and can g.end_turn(), "there is always a way on")
    g.end_turn()
    assert(can g.offer(), "a new turn")
    g.end_turn()
    assert(g.is_done(), "over")
    return 0
```

Limit the rounds of the whole game too, at a number that no real game reaches. In every position one move has to be legal, or
the game is stuck.

## Play whole games, and replay them

This finds moves that change their own arguments, games that get stuck and games that don't end. Any game can use it as it is:

```rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm lights : BInt<0, 8>
    lights = 7
    while lights.value > 0:
        act take(BInt<1, 3> amount) { amount.value <= lights.value }
        lights.value = lights.value - amount.value

fun play_out(Int seed, Vector<AnyGameAction> moves) -> Game:
    let g = play()
    let any : AnyGameAction
    let all = enumerate(any)
    let number = seed + 0                # a copy, because arguments are references
    while !g.is_done():
        assert(moves.size() < 1000, "the game ends")
        let legal : Vector<AnyGameAction>
        for move in all:
            if can apply(move, g):
                legal.append(move)
        assert(!legal.empty(), "a move is always legal")
        let chosen = legal.get(number % legal.size())
        number = (number * 31 + 17) % 10007
        apply(chosen, g)
        moves.append(chosen)
    return g

fun main() -> Int:
    let seed = 0
    while seed != 20:
        let moves : Vector<AnyGameAction>
        let g = play_out(seed, moves)
        let again = play()
        for move in moves:
            assert(can apply(move, again), "the same moves are legal again")
            apply(move, again)
        assert(equal(g, again), "and end in the same position")
        seed = seed + 1
    return 0
```

To see which moves random games never play, add `import serialization.print` and `print(chosen)`, play some hundred games, and
count. Compile it first, because that is much faster than the interpreter for many games:

```bash
rlc tests/random_games.rl -i src -i tests -o build/random_games --O2
```

```bash
build/random_games | grep -o '^[A-Za-z_]*' | sort | uniq -c | sort -n
```

A move that is missing or rare needs a test of its own in `tests/`. Take the `print` out again.
