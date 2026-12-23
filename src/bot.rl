import game

# Computer players. The website finds every function whose name starts with bot_, and calls it with a copy of the game, the
# player it moves for, and a random number. Without `luck`, a bot always answers the same position in the same way.

fun take(Int amount) -> AnyGameAction:
    let move : GameTake
    move.amount.value = amount
    let any : AnyGameAction
    any = move
    return any

# Takes one or two without thinking.
fun bot_easy(Game g, Int player, Int luck) -> AnyGameAction:
    let two = take(2)
    if luck % 2 == 0 and can apply(two, g):
        return two
    return take(1)

# Leaves a multiple of three whenever it can, which always wins.
fun bot_expert(Game g, Int player, Int luck) -> AnyGameAction:
    let amount = g.lights.value % 3
    if amount != 0:
        return take(amount)
    return bot_easy(g, player, luck)
