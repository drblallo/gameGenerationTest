---
name: game-training
description: Train a neural network to play a Rulebook game with rlc-learn, and judge what it shows. Use only when somebody asks to train, evaluate or resume a learned player, about build/agent.pt, observations, "not tensorable" warnings, or whether training results say something about balance. The website and normal bots don't need this.
---

# Train a player

Training is optional. The website never uses a trained player, and for most balance questions, experiments with written bots are quicker. See
the skill `game-bots-experiments`. Train when the designer asks for it, or wants to find strategies nobody thought of.

## Before you start

- `check`, `check-scores` and `fuzz` pass. A network learns every mistake in the rules, and uses it.
- It needs the full package `rl_language` with PyTorch, which can take several GB. `rl_language_core` isn't enough.
- `get_num_players` has to return an `Int`. A game with a range of players can't be trained as it is.
- Moves have to be countable: `BInt`, `Bool`, enums, or classes of them.

### What the network sees

| Type | It sees |
| --- | --- |
| `BInt` | One number for each possible value. For kinds and choices |
| `LinearlyDistributedInt` | One number in total. For quantities, such as health |
| `BoundedVector` | All places, also the empty ones |
| `Int`, `Vector` | **Nothing**, with the warning `not tensorable` |
| `Hidden` | Nothing |
| `HiddenInformation` | Only the player in `owner` sees it, or everybody if that is -1 |

Read all warnings at the start of `train`. A field in them is one that the player can't take into account. Either give it a type
with limits, or put it in a `Hidden` if that is right.

### Prove that no secret leaks

Change a secret and compare what each player sees. Put this into a test for a game with secrets:

```rl
import action
import bounded_arg
import hidden
import observation

@classes
act play() -> Game:
    frm deck : Hidden<BInt<0, 6>>
    frm hand : HiddenInformation<BInt<0, 6>>
    hand.set_visible_by_player(1)
    act go()

fun seen_by(Game g, Int player) -> Vector<Float>:
    let result : Vector<Float>
    result.resize(observation_tensor_size(g))
    to_observation_tensor(g, player, result)
    return result

fun main() -> Int:
    let g = play()
    let other = g
    other.hand.value.value = 4
    assert(equal(seen_by(g, 0), seen_by(other, 0)), "player 0 can't see the hand of player 1")
    assert(!equal(seen_by(g, 1), seen_by(other, 1)), "player 1 sees it")
    other = g
    other.deck.value.value = 3
    assert(equal(seen_by(g, 1), seen_by(other, 1)), "nobody sees the deck")
    return 0
```

Change the secret so that the position could still happen, and look at fields that are calculated from it. Legal moves can leak too.

### What it wants

`score` in `src/training.rl` is the goal: here 1 for a win and -1 for a loss, at the end of the game. The network does what the score says,
and not what you meant. Extra points for things on the way change the goal, so ask the designer first.

## Train and look

```bash
cmake --build build --target train
```

```bash
cmake --build build --target evaluate
```

- **`train` replaces `build/agent.pt`.** Copy a good one to another name first.
- The default of 8,192 decisions only shows that everything works. For more, run `cmake -S . -B build -DTRAIN_STEPS=1000000`. Tell the user how long the
  first steps took before you start a long one, and run it in the background.
- `build/train.log` has a line for each update. `eval/vs_random_win_rate` says how often it beats random moves. In short runs it is there once, or not at
  all.
- `evaluate` lets the network play five games against itself, and writes the moves and scores into `build/games.log`. Read them: does it do something
  silly, or something clever that the rules shouldn't allow?
- `rlc-learn --help` has all options, such as `--load` to go on from a file, `--seed`, `--random-opponent-ratio` and `--eval-games`.

After a change to the rules, the fields or the moves, old networks don't fit any more. Train again.

## What the result means

| You see | It means |
| --- | --- |
| `train` ends without an error | It works. Nothing about how good it is |
| It beats random moves | It learned something. Compare with your best written bot too |
| It hardly beats random moves | Too short, the network can't see something important, or luck decides the game |
| One seat wins more in five games | Nothing. That happens by luck |

For a statement about balance, keep one opponent for all games, swap the seats, count ties, play hundreds of games, and say how many. With n games, a win rate
is only exact to about 1/√n: 100 games are ±10 points, and 1,000 are ±3. Say which players it was, because better ones may find something else. Propose changes
to the rules, and let the designer decide.

If somebody asks for a trained player on the website: it can't use one. Write down what it does well as a bot instead.
