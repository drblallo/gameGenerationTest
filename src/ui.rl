import game
import ui.scene

using Lights = Field<"lights", Label<Text{prefix: "Lights remaining: "}>>
using Turn = Field<"player", Label<Text{prefix: "Player (winner at zero): "}>>

map to_scene:
    Game -> Column<Lights, Turn, ActionButtons<GameTake>>
