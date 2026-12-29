# Choose a reference by the problem you have

These folders are independent. Several define their own `Game` and `play`. Keep each example on its own include path. Copy the smallest relevant pattern to `src/` and test it against the designer's rules.

| Question | Read first | Look for |
| --- | --- | --- |
| How do I pass a private screen? | [Private turns](hotseat/README.md) | Cover, confirmation and pixel tests |
| How do I click a board square? | [Tic-tac-toe](tic_tac_toe/README.md) | Row and column bindings |
| How do the tools fit together? | [Battleship](battleship/README.md) | A scripted prototype, hidden setup, fuzzer, UI and scoring |
| How do I represent chance? | [Blackjack](blackjack/README.md) | Random turns and hidden cards |
| How do I select a unit and give an order? | [Space Hulk](space_hulk/README.md) | Stateful selection and nested actions |
| How does a larger project connect to an engine? | [Skirmish](skirmish/README.md) | Modular rules, CMake, Godot and Python |

After setup, run `cmake --build build --target examples-check` from the repository root. This checks the six Rulebook entry points with the installed compiler, shows the four with an interface as text, and runs the local hotseat privacy test. Lines starting with `# RUN:` belong to upstream’s test runner. Use the commands in these guides locally.

## Source and licenses

Tic-tac-toe, Battleship, Blackjack and Space Hulk are from [RLC 0.6.1](https://github.com/drblallo/rlc/tree/b13ab59be73b4d57e79dad3f8661308250ce2a41) under [Apache 2.0](LICENSE.TXT). Skirmish is from [rl-language/skirmish](https://github.com/rl-language/skirmish/tree/687d0360088dee270ac43311f157f6b0d6996c7e) under its [MIT license](skirmish/LICENSE). These are source snapshots, with local README files for navigation. The [source guide](../docs/rulebook-reference.md) links to Rulebook 0.6.1, the version used to check these snapshots. The website has an older one, which [writes `Field` differently](../README.md#the-website-has-an-older-rulebook).
