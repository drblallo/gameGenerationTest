# Blackjack — automatic and human turns

In [black_jack.rl](black_jack.rl), trace `play`, `shuffle` and `get_current_player`. Notice how `Hidden` protects the deck and dealer hand from the model. Keep random choices explicit so a test can supply the same sequence twice.

```bash
rlc-random examples/blackjack/black_jack.rl
```

Find the point where shuffle choices give way to a hit or stand. Decide which choices in your own game belong to chance and which belong to the player.
