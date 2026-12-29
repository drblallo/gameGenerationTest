import game
import ui.scene

# The pictures are in images/. Both the website and `play` look for them there.
const HUNG = 7

# Whether each light of the string burns, from left to right.
fun string_of_lights(Game game) -> BInt<0, 2>[7]:
    let burning : BInt<0, 2>[7]
    let i = 0
    while i != HUNG:
        burning[i].value = int(i < game.lights.value)
        i = i + 1
    return burning

fun light_x(Game game, Int light) -> Int:
    return 40 + (light * 60)

# The string hangs lowest in the middle.
fun light_y(Game game, Int light) -> Int:
    let off = light - 3
    return 64 - (off * off * 3)

fun status(Game game) -> String:
    let player = "Player "s + to_string(game.player.value + 1)
    if game.is_done():
        return player + " wins"s
    return player + ", take one or two of the "s + to_string(game.lights.value) + " lights"s

# Rulebook 0.6 writes a Field in another way than the 0.5 of the website. Functions work in both.
fun amount_taken(GameTake move) -> Int:
    return move.amount.value

map button_content:
    GameTake -> Computed<amount_taken, Label<Text{prefix: "Take "}>>

map to_scene:
    Game -> Column<
        Computed<status, Label<Text{}>>,
        Layers<
            Picture<"string.png", 440, 110>,
            Computed<string_of_lights, Placed<light_x, light_y, PictureOf<"light_{}.png", 50, 60>>>
        >,
        ActionButtons<GameTake>
    >
