---
name: game-bots-experiments
description: Write computer players in src/bot.rl, and experiments in src/experiments.rl that answer questions about a Rulebook game with charts, such as who wins, how long games last, which moves are made, and what if the start were different. Use for bot_, experiment_ and configure_ functions, charts, heatmaps, balance questions, and their tests. Not for uploading them (game-publish) or neural networks (game-training).
---

# Bots and experiments

The website plays thousands of games with the bots, and calls each experiment once for every finished game. It finds the functions
by reading the text: write each signature **on one line**, exactly in the forms below.

## Bots

`fun bot_NAME(Game g, Int player, Int luck) -> AnyGameAction` in `src/bot.rl`:

```rl
# src/game.rl
import action
import bounded_arg

@classes
act play() -> Game:
    frm lights : BInt<0, 8>
    frm player : BInt<0, 2>
    lights.value = 7
    while lights.value > 0:
        act take(BInt<1, 3> amount) { amount.value <= lights.value }
        lights.value = lights.value - amount.value
        if lights.value != 0:
            player.value = 1 - player.value
```

```rl
# src/bot.rl
import game

fun legal_moves(Game g) -> Vector<AnyGameAction>:
    let legal : Vector<AnyGameAction>
    let any : AnyGameAction
    for move in enumerate(any):
        if can apply(move, g):
            legal.append(move)
    return legal

# Plays any legal move.
fun bot_random(Game g, Int player, Int luck) -> AnyGameAction:
    let legal = legal_moves(g)
    return legal.get(luck % legal.size())

# How good a position is for a player. Change this for your game.
fun value_for(Game g, Int player) -> Int:
    if g.is_done():
        if g.player.value == player:
            return 100
        return -100
    if g.lights.value % 3 == 0:
        return 10
    return 0

# Tries every move, and takes the one that looks best right after it.
fun bot_careful(Game g, Int player, Int luck) -> AnyGameAction:
    let legal = legal_moves(g)
    let best = legal.get(luck % legal.size())
    let best_value = -1000
    for move in legal:
        let after = g
        apply(move, after)
        let value = value_for(after, player)
        if value > best_value:
            best_value = value
            best = move
    return best
```

- Return a **legal** move in every position, in much less than a second. One illegal move makes the build of the website fail.
- `g` is a copy, so try moves on copies of it. It also has what is hidden from the player: **don't look at that**. Trying a move
  that reveals something is looking too.
- `luck` is a random number from 0 up. Leave it out only if the bot should always answer in the same way.
- The comment right above says what the bot does, in one or two sentences of up to 300 characters. Everybody can read it, so no notes for yourself.
- The first bot also plays the test games of each build, and takes over for somebody who leaves. There can be 10.

Test every bot over whole games, in every seat and with different luck, in `tests/bots.rl`:

```rl
# tests/bots.rl
import bot

fun main() -> Int:
    let wins = 0
    let seed = 0
    while seed != 40:
        let g = play()
        let luck = seed + 0
        while !g.is_done():
            let move : AnyGameAction
            if g.player.value == 0:
                move = bot_careful(g, 0, luck)
            else:
                move = bot_random(g, 1, luck)
            assert(can apply(move, g), "a bot chose an illegal move")
            apply(move, g)
            luck = (luck * 31 + 17) % 10007
        if g.player.value == 0:
            wins = wins + 1
        seed = seed + 1
    assert(wins == 40, "seven lights are won for whoever starts well")
    return 0
```

Then offer the designer a game against it. `cmake -S . -B build -DBOT=careful` chooses which one, and `play-bot` starts it.

## Experiments

One function for each question, `fun experiment_NAME(Game g, Vector<AnyGameAction> moves) -> TYPE`. `g` is the last position, and
`moves` has all moves, also those of luck. Return only what happened in **this one game**. The website adds up all games.

| Question | Type |
| --- | --- |
| Who wins? What share is each? | `Percentage` |
| How long, how many, how much? | `Distribution` |
| Which squares or hexes are used? | `Heatmap` |
| Which places on a map picture? | `PictureHeatmap` |
| Do two numbers go together? | `Scatterplot` |
| Does a choice win? | `WinRate` |
| How does it change over the game? | `Lines` |

How to fill each one, with an example, is in [references/charts.md](references/charts.md).

- To look at positions in the middle, add a third argument, `Game start`. Copy it with `let now = start`, and `apply` the moves
  one by one. Only such experiments also run for other starts.
- The comment right above is public. Its first line is the title, up to 80 characters. Name what is measured, such as "Rounds per game". The
  lines below say what is counted and how to read it. No empty line between comment and `fun`.
- `actions` is a keyword, so call the argument `moves`.
- There can be 20 experiments.

**Read results with care.** They say what happens when these bots play. If both are weak, it says little about good players. Compare
with the same bot on every seat, and swap the seats. A choice that wins more often may just be one that players make when they are
ahead.

## What if the game began differently?

`fun configure_NAME(RNG rng) -> Game`, also in `src/experiments.rl`, is one more start for test games. Real matches always begin with `play()`:

```rl
import game
import rng

# One to three lights fewer
# Shows whether the number of lights decides who wins.
fun configure_fewer_lights(RNG rng) -> Game:
    let g = play()
    g.lights.value = g.lights.value - rng.randint(1, 4)
    return g

fun main() -> Int:
    let seed = 0
    while seed != 30:
        let number = seed + 0            # make_rng changes the variable that it gets
        let g = configure_fewer_lights(make_rng(number))
        assert(g.lights.value >= 4 and g.lights.value <= 6, "1, 2 or 3 fewer")
        seed = seed + 1
    return 0
```

- Nobody checks the position, so keep it one that could happen: what a player gets comes from the bank.
- `rng.randint(1, 4)` is 1 to 3. Leave the argument out if nothing is random. This is the only place for `RNG`.
- There can be 10, with names of up to 30 characters. Play whole games from each in `tests/experiments.rl`.
- If people choose the number of players, it takes one more argument. See "Two to four players" in the skill `game-rules`.

**Done when** `check` passes, with a test for every bot, and the numbers of every experiment for one known game. To publish only new
experiments, the website needs no new version. See `game-publish`.
