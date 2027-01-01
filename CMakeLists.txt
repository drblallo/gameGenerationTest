cmake_minimum_required(VERSION 3.24)
project(GameGenerationTest LANGUAGES NONE)

set(bin "${CMAKE_CURRENT_SOURCE_DIR}/.venv/bin")

set(rlc_DIR "${CMAKE_CURRENT_SOURCE_DIR}/.venv/share/rlc/cmake")
find_package(rlc CONFIG REQUIRED PATHS "${rlc_DIR}" NO_DEFAULT_PATH)
set(src "${CMAKE_CURRENT_SOURCE_DIR}/src")
set(FUZZ_RUNS 10000 CACHE STRING "Inputs per fuzz mode")
set(FUZZ_SEED 42 CACHE STRING "libFuzzer seed")
set(FUZZ_MAX_LEN 1024 CACHE STRING "Maximum input size in bytes")
set(TRAIN_STEPS 8192 CACHE STRING "Decisions per training run")
enable_testing()

rlc(game SHARED INPUT src/game.rl OUTPUT libgame.so INCLUDES src)
add_custom_target(simulation ALL DEPENDS game)

# The website has its own copy of the types in tools/site.
foreach(name IN ITEMS rules scoring bots experiments)
  rlc_add_test(${name} INPUT tests/${name}.rl INCLUDES src tests tools/site)
endforeach()
add_custom_target(check COMMAND "${CMAKE_CTEST_COMMAND}" -R "^(rules|bots|experiments)$" --output-on-failure
  DEPENDS rules bots experiments USES_TERMINAL VERBATIM)
add_custom_target(check-scores COMMAND "${CMAKE_CTEST_COMMAND}" -R "^scoring$" --output-on-failure
  DEPENDS scoring USES_TERMINAL)

# fuzz-MODE looks for mistakes. trace/MODE plays one saved input again and prints it: the moves, or each screen for ui.
# legal, bytes and ui come with Rulebook. setup is in tests/entry.
# Both are fast, with -O2, but keep the checks of preconditions and bounds, which -O2 alone removes. DEBUG_INFO is -g, which
# rlc_add_fuzzer can't pass.
find_program(STDBUF stdbuf REQUIRED)
function(fuzz_program target mode input output print)
  rlc(${target} INPUT tests/${input}.rl INCLUDES src tests OUTPUT ${output} OPTIMIZE DEBUG_INFO
    FUZZ FUZZ_MODE ${mode} FUZZ_PRINT ${print} EXTRA_ARGS --emit-precondition-checks --emit-bound-checks)
endfunction()
function(fuzz_mode mode input print)
  fuzz_program(build-fuzz-${mode} ${mode} ${input} fuzz-${mode}-fuzzer nothing)
  fuzz_program(trace-${mode} ${mode} ${input} trace/${mode} ${print})
  # Without a buffer, the message of a failed assert isn't lost. Without len_control, short runs try long games too.
  add_custom_target(fuzz-${mode}
    COMMAND "${STDBUF}" -o0 "${CMAKE_CURRENT_BINARY_DIR}/fuzz-${mode}-fuzzer"
      -runs=${FUZZ_RUNS} -seed=${FUZZ_SEED} -max_len=${FUZZ_MAX_LEN} -len_control=0
    USES_TERMINAL VERBATIM)
  add_dependencies(fuzz-${mode} build-fuzz-${mode} trace-${mode})
endfunction()

fuzz_mode(legal invariants actions)
fuzz_mode(bytes invariants actions)
fuzz_mode(setup invariants actions)
fuzz_mode(ui fuzz_ui tree)
add_custom_target(fuzz DEPENDS fuzz-legal fuzz-bytes)

# A whole random game, with each screen as text. Stays in build/random-game, for build/trace/ui.
add_custom_target(trace
  COMMAND bash -c "head -c 1024 /dev/urandom > random-game && trace/ui -detect_leaks=0 random-game 2>&1"
  DEPENDS trace-ui USES_TERMINAL VERBATIM)

# The interface as text, from the interpreter. Neither compiles the game. Writing the page's code first finds mistakes that the text
# leaves out without a word, such as a field with two steps. training.rl says who has the turn.
add_custom_target(layout
  COMMAND rlc::rlc "${src}/ui.rl" -i "${src}" --interpret=canvas -o "${CMAKE_CURRENT_BINARY_DIR}/layout.mjs"
  COMMAND rlc::rlc "${src}/ui.rl" "${src}/training.rl" -i "${src}" --interpret=show USES_TERMINAL VERBATIM)
add_custom_target(play-text COMMAND rlc::rlc "${src}/ui.rl" "${src}/training.rl" -i "${src}" --interpret=play_ui
  USES_TERMINAL VERBATIM)

# The Python tools also launch rlc as a subprocess.
set(tools "${CMAKE_COMMAND}" -E env "PATH=${bin}:$ENV{PATH}" "OMP_NUM_THREADS=1")
# The interface runs in a browser, like on the website. desk.rl adds the bots to it.
set(web "${CMAKE_CURRENT_BINARY_DIR}/web")
set(browser ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tools/browser.py")
function(page name out)
  add_custom_target(${name} COMMAND bash "${CMAKE_CURRENT_SOURCE_DIR}/web/build.sh" "${out}" ${ARGN}
    WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}" VERBATIM)
endfunction()
page(web "${web}" tools/desk.rl web/index.html images)
add_custom_target(play COMMAND ${browser} open "${web}" DEPENDS web USES_TERMINAL VERBATIM)
set(BOT expert CACHE STRING "The bot that play-bot plays against")
# In a window of this computer, which draws the game again whenever src/ui.rl is saved. Ctrl and a click open the code of a widget.
add_custom_target(play-live COMMAND ${tools} rlc-pygame tools/desk.rl -i "${src}" --assets images --viewer 0 --editor
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}" USES_TERMINAL VERBATIM)
add_custom_target(play-bot COMMAND ${browser} open "${web}" "?bot=${BOT}&seat=1" DEPENDS web USES_TERMINAL VERBATIM)
add_custom_target(preview COMMAND ${browser} picture "${web}" "${CMAKE_CURRENT_BINARY_DIR}/preview.png" DEPENDS web VERBATIM)
add_custom_target(clicks COMMAND ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tests/clicks.py" "${web}"
  DEPENDS web VERBATIM)
add_custom_target(zip COMMAND "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tools/site.py" zip VERBATIM)
add_custom_target(train
  DEPENDS check-scores
  COMMAND ${tools} bash -o pipefail -c "rlc-learn \"$@\" 2>&1 | tee train.log" train "${src}/training.rl" -i "${src}"
    --no-tensorboard --envs 8 --steps-per-env 64 --total-steps ${TRAIN_STEPS} -o agent.pt
  USES_TERMINAL VERBATIM)
add_custom_target(evaluate
  COMMAND ${tools} rlc-play "${src}/training.rl" agent.pt -i "${src}"
    --iterations 5 --print-scores -o games.log
  COMMAND "${CMAKE_COMMAND}" -E cat games.log
  USES_TERMINAL VERBATIM)

# Runs every example in the skills for coding agents.
add_custom_target(check-skills COMMAND ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tools/check_skills.py"
  USES_TERMINAL VERBATIM)

add_custom_target(examples-check)
function(check_example entry)
  set(file "${CMAKE_CURRENT_SOURCE_DIR}/examples/${entry}.rl")
  get_filename_component(dir "${file}" DIRECTORY)
  add_custom_command(TARGET examples-check POST_BUILD COMMAND rlc::rlc "${file}" -i "${dir}" ${ARGN} VERBATIM)
endfunction()
set(example "${CMAKE_CURRENT_BINARY_DIR}/example")
foreach(entry IN ITEMS skirmish/src/full_game blackjack/black_jack)
  check_example(${entry} --type-checked -o "${example}.mlir")
endforeach()
# Showing an interface also checks its rules, which the type checker alone doesn't.
foreach(entry IN ITEMS battleship/board tic_tac_toe/tic_tac_toe_ui space_hulk/ui hotseat/cards)
  check_example(${entry} --interpret=show -o "${example}.txt")
endforeach()

# Only for the report: -O2 merges the functions of the game, and then the coverage of its files can't be counted.
foreach(mode IN ITEMS legal bytes)
  rlc(coverage-${mode} INPUT tests/invariants.rl INCLUDES src tests OUTPUT coverage/${mode} DEBUG_INFO
    FUZZ FUZZ_MODE ${mode} FUZZ_PRINT actions)
endforeach()
add_custom_target(fuzz-report
  COMMAND ${tools} "${bin}/python" tools/fuzz_report.py "${CMAKE_CURRENT_BINARY_DIR}"
    "${FUZZ_RUNS}" "${FUZZ_SEED}" "${FUZZ_MAX_LEN}"
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
  DEPENDS coverage-legal coverage-bytes USES_TERMINAL VERBATIM)

set(private "${CMAKE_CURRENT_BINARY_DIR}/hotseat")
page(hotseat-page "${private}" examples/hotseat/cards.rl examples/hotseat/index.html)
add_custom_target(hotseat COMMAND ${browser} open "${private}" DEPENDS hotseat-page USES_TERMINAL VERBATIM)
add_custom_target(check-privacy
  COMMAND ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/examples/hotseat/check.py" "${private}"
  DEPENDS hotseat-page VERBATIM)
add_dependencies(examples-check check-privacy)
