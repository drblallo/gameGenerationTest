import action
import bounded_arg

# Last Lantern. The player who takes the last light wins.
using Count = BInt<1, 3>

@classes
act play() -> Game:
    frm lights : BInt<0, 8>
    frm player : BInt<0, 2>
    lights.value = 7
    while lights.value > 0:
        act take(Count amount) { amount.value <= lights.value }
        lights.value = lights.value - amount.value
        if lights.value != 0:
            player.value = 1 - player.value
