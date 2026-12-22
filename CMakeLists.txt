cmake_minimum_required(VERSION 3.24)
project(GameGenerationTest LANGUAGES NONE)

set(bin "${CMAKE_CURRENT_SOURCE_DIR}/.venv/bin")
execute_process(COMMAND "${bin}/python" -c
  "from importlib.metadata import version; print(version('rl_language'), version('rl_language_core'))"
  OUTPUT_VARIABLE versions OUTPUT_STRIP_TRAILING_WHITESPACE)
if(NOT versions STREQUAL "0.5.0 0.5.0")
  message(FATAL_ERROR "Install requirements.txt into .venv first (see README.md).")
endif()

# Resolve even the bare 'rlc' command inside the wheel's helper locally.
set(rlc_DIR "${CMAKE_CURRENT_SOURCE_DIR}/.venv/share/rlc/cmake")
find_package(rlc CONFIG REQUIRED PATHS "${rlc_DIR}" NO_DEFAULT_PATH)
add_executable(rlc IMPORTED)
set_target_properties(rlc PROPERTIES IMPORTED_LOCATION "${bin}/rlc")
set(src "${CMAKE_CURRENT_SOURCE_DIR}/src")
rlc(game SHARED INPUT src/game.rl OUTPUT libgame.so EXTRA_ARGS -i "${src}")
add_custom_target(simulation ALL DEPENDS game)

# The 0.5.0 helper adds -O2 to OUTPUT. Keep checks enabled here.
enable_testing()
function(checked_test name)
  add_custom_command(OUTPUT ${name}-test
    COMMAND rlc "${CMAKE_CURRENT_SOURCE_DIR}/tests/${name}.rl" -i "${src}" -MD -o ${name}-test
    DEPENDS "tests/${name}.rl" DEPFILE ${name}-test.dep VERBATIM)
  add_custom_target(${name} DEPENDS ${name}-test)
  add_test(NAME ${name} COMMAND "${CMAKE_CURRENT_BINARY_DIR}/${name}-test")
endfunction()
checked_test(rules)
checked_test(scoring)
add_custom_target(test_binaries ALL DEPENDS rules scoring)
add_custom_target(check COMMAND "${CMAKE_CTEST_COMMAND}" -R "^rules$" --output-on-failure
  DEPENDS rules USES_TERMINAL)
add_custom_target(check-scores COMMAND "${CMAKE_CTEST_COMMAND}" -R "^scoring$" --output-on-failure
  DEPENDS scoring USES_TERMINAL)

set(FUZZ_RUNS 10000 CACHE STRING "Inputs per fuzz run")
set(TRAIN_STEPS 8192 CACHE STRING "Decisions per training run")
find_program(CLANG_EXECUTABLE clang REQUIRED)
add_custom_target(fuzz
  COMMAND rlc "${CMAKE_CURRENT_SOURCE_DIR}/tests/fuzz.rl" -i "${src}" --fuzzer --clang "${CLANG_EXECUTABLE}" -o fuzz-game
  COMMAND ./fuzz-game -runs=${FUZZ_RUNS} -seed=42
  USES_TERMINAL VERBATIM)

# The Python tools also launch rlc as a subprocess.
set(tools "${CMAKE_COMMAND}" -E env "PATH=${bin}:$ENV{PATH}" "OMP_NUM_THREADS=1")
add_custom_target(play
  COMMAND ${tools} rlc-pygame "${src}/ui.rl" -i "${src}" --move-every 0
  USES_TERMINAL VERBATIM)
add_custom_target(preview
  COMMAND ${tools} SDL_VIDEODRIVER=dummy rlc-pygame "${src}/ui.rl" -i "${src}"
    --frames 2 --move-every 0 --screenshot preview.png
  VERBATIM)
add_custom_target(train
  DEPENDS check-scores
  COMMAND ${tools} rlc-learn "${src}/training.rl" -i "${src}"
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
    COMMAND rlc "${file}" -i "${dir}" --type-checked -o "${CMAKE_CURRENT_BINARY_DIR}/example.mlir"
    VERBATIM)
endforeach()

add_custom_target(clicks
  COMMAND ${tools} SDL_VIDEODRIVER=dummy "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tests/clicks.py"
  VERBATIM)
