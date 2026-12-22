import game
import machine_learning

fun get_num_players() -> Int:
    return 2

fun get_current_player(Game g) -> Int:
    if g.is_done():
        return -4
    return g.player.value

fun score(Game g, Int player_id) -> Float:
    if !g.is_done():
        return 0.0
    if g.player.value == player_id:
        return 1.0
    return -1.0
