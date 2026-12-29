# Two to four players

For a game that any number of people can play, the website lets them choose it for each match. `get_num_players` then returns a
class with `min` and `max`, and the first move of the game is `set_players_count`:

```rl
# src/game.rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm acting = -1
    act set_players_count(frm BInt<2, 5> players)
    frm points : Int[4]
    frm turn = 0
    while turn < players.value * 3:
        acting = turn % players.value
        act score_points(BInt<0, 4> amount)
        points[acting] = points[acting] + amount.value
        turn = turn + 1
```

```rl
# src/training.rl
import game

cls PlayersCount:
    Int min
    Int max

fun get_num_players() -> PlayersCount:
    let count : PlayersCount
    count.min = 2
    count.max = 4
    return count

fun get_current_player(Game g) -> Int:
    if g.is_done():
        return -4
    return g.acting

fun score(Game g, Int player_id) -> Float:
    return float(g.points[player_id])
```

```rl
import training

fun main() -> Int:
    let g = play()
    assert(get_current_player(g) == -1, "nobody chooses it during the match")
    let count : BInt<2, 5>
    count.value = 3
    g.set_players_count(count)
    let turn = 0
    while !g.is_done():
        assert(get_current_player(g) == turn % 3, "three take turns")
        let amount : BInt<0, 4>
        amount.value = turn % 3
        g.score_points(amount)
        turn = turn + 1
    assert(turn == 9 and score(g, 2) == 6.0, "three turns each")
    return 0
```

- The name `set_players_count` and one argument are fixed. Nothing can come before it, and `play` has no arguments.
- `BInt<2, 5>` is 2 to 4. Make arrays large enough for the most, and use `players.value` everywhere else.
- The website makes this move, so it needs no button. Here, the page in the browser picks a number at random.
- Test the smallest and the largest number.
- It is the first of the moves that experiments get. Each `configure_NAME` takes the number as its last argument, `Int players`,
  and makes the move itself.
- `rlc-learn` can't train such a game: it wants `get_num_players() -> Int`. Tell the designer before you change to this, if they
  train players.
