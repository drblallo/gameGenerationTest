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
foreach(name IN ITEMS rules scoring drivers bots experiments)
  rlc_add_test(${name} INPUT tests/${name}.rl INCLUDES src tests tools/site)
endforeach()
add_custom_target(check COMMAND "${CMAKE_CTEST_COMMAND}" -R "^(rules|bots|experiments)$" --output-on-failure
  DEPENDS rules bots experiments USES_TERMINAL VERBATIM)
add_custom_target(check-scores COMMAND "${CMAKE_CTEST_COMMAND}" -R "^scoring$" --output-on-failure
  DEPENDS scoring USES_TERMINAL)

function(fuzz_mode name input)
  rlc_add_fuzzer(${name} INPUT tests/${input}.rl INCLUDES src tests
    RUNS ${FUZZ_RUNS} SEED ${FUZZ_SEED} MAX_LEN ${FUZZ_MAX_LEN})
endfunction()

add_custom_target(check-drivers
  COMMAND "${CMAKE_CTEST_COMMAND}" -R "^drivers$" --output-on-failure
  DEPENDS drivers USES_TERMINAL)
fuzz_mode(fuzz-raw fuzz)
fuzz_mode(fuzz-setup fuzz_setup)
add_dependencies(fuzz-setup check-drivers)
fuzz_mode(fuzz-legal fuzz_legal)
fuzz_mode(fuzz-audit fuzz_audit)
add_custom_target(fuzz DEPENDS fuzz-raw fuzz-legal fuzz-audit)
foreach(mode IN ITEMS raw legal audit)
  add_dependencies(fuzz-${mode} check-drivers)
endforeach()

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

add_custom_target(examples-check)
foreach(entry IN ITEMS skirmish/src/full_game blackjack/black_jack battleship/board
                       tic_tac_toe/tic_tac_toe_ui space_hulk/ui)
  set(file "${CMAKE_CURRENT_SOURCE_DIR}/examples/${entry}.rl")
  get_filename_component(dir "${file}" DIRECTORY)
  add_custom_command(TARGET examples-check POST_BUILD
    COMMAND rlc::rlc "${file}" -i "${dir}" --type-checked -o "${CMAKE_CURRENT_BINARY_DIR}/example.mlir"
    VERBATIM)
endforeach()

add_custom_target(fuzz-report
  COMMAND ${tools} "${bin}/python" tools/fuzz_report.py "${CMAKE_CURRENT_BINARY_DIR}"
    "${FUZZ_RUNS}" "${FUZZ_SEED}" "${FUZZ_MAX_LEN}" "${RLC_CLANG}"
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
  DEPENDS check-drivers USES_TERMINAL VERBATIM)

set(private "${CMAKE_CURRENT_BINARY_DIR}/hotseat")
page(hotseat-page "${private}" examples/hotseat/cards.rl examples/hotseat/index.html)
add_custom_target(hotseat COMMAND ${browser} open "${private}" DEPENDS hotseat-page USES_TERMINAL VERBATIM)
add_custom_target(check-privacy
  COMMAND ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/examples/hotseat/check.py" "${private}"
  DEPENDS hotseat-page VERBATIM)
add_dependencies(examples-check check-privacy)
