import game
import range
import ui.scene

# The pictures are in images/. Both the website and `play` look for them there.
enum Light:
  out
  burning

# The whole string, from left to right.
fun string_of_lights(Game game) -> Light[7]:
  let lights : Light[7]
  for i in range(game.lights.value):
    lights[i] = Light::burning
  return lights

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

map button_content:
  GameTake -> Field<GameTake.amount, Label<Text{prefix: "Take "}>>

# The first rule says where things go, and the last one what a light looks like.
map to_scene:
  Game -> Column<
      Computed<status, Label<Text{}>>,
      Layers<
          Picture<"string.png", 440, 110>,
          Computed<string_of_lights, Placed<light_x, light_y>>
      >,
      ActionButtons<GameTake>
  >
  Light -> PictureOf<"light_{}.png", 50, 60>
