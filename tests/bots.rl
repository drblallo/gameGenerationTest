import training
import bot

# Plays all games between two bots, with every kind of luck, and checks that they only make legal moves.
fun check_move(Game g, AnyGameAction move):
    assert(can apply(move, g), "A bot chose an illegal move")

fun winner(Int expert, Int luck) -> Int:
    let g = play()
    let turn = luck
    while !g.is_done():
        let player = get_current_player(g)
        let copy = g
        let move : AnyGameAction
        if player == expert:
            move = bot_expert(copy, player, turn)
        else:
            move = bot_easy(copy, player, turn)
        check_move(g, move)
        apply(move, g)
        turn = turn / 2
    return g.player.value

fun main() -> Int:
    let luck = 0
    while luck != 128:
        # Seven lights are good for whoever starts and knows how.
        assert(winner(0, luck) == 0, "The expert wins when it starts")
        winner(1, luck)
        winner(-1, luck)
        luck = luck + 1
    return 0
