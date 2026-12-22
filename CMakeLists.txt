cmake_minimum_required(VERSION 3.24)
project(GameGenerationTest LANGUAGES NONE)

set(bin "${CMAKE_CURRENT_SOURCE_DIR}/.venv/bin")
execute_process(COMMAND "${bin}/python" -c
  "from importlib.metadata import version; print(version('rl_language'), version('rl_language_core'))"
  OUTPUT_VARIABLE versions OUTPUT_STRIP_TRAILING_WHITESPACE)
if(NOT versions STREQUAL "0.5.0 0.5.0")
  message(FATAL_ERROR "Install requirements.txt into .venv first (see README.md).")
endif()

set(rlc_DIR "${CMAKE_CURRENT_SOURCE_DIR}/.venv/share/rlc/cmake")
find_package(rlc CONFIG REQUIRED PATHS "${rlc_DIR}" NO_DEFAULT_PATH)
set(src "${CMAKE_CURRENT_SOURCE_DIR}/src")
set(tests "${CMAKE_CURRENT_SOURCE_DIR}/tests")
set(FUZZ_RUNS 10000 CACHE STRING "Inputs per fuzz mode")
set(FUZZ_SEED 42 CACHE STRING "libFuzzer seed")
set(FUZZ_MAX_LEN 256 CACHE STRING "Maximum input size in bytes")
set(TRAIN_STEPS 8192 CACHE STRING "Decisions per training run")
enable_testing()

# The published 0.5.0 wheel predates the package's test and fuzz helpers.
# Its rlc(OUTPUT ...) forces -O2, so checked programs need a direct command.
if(NOT TARGET rlc::rlc)
  add_executable(rlc IMPORTED)
  set_target_properties(rlc PROPERTIES IMPORTED_LOCATION "${bin}/rlc")
  add_executable(rlc::rlc ALIAS rlc)
endif()
rlc(game SHARED INPUT src/game.rl OUTPUT libgame.so EXTRA_ARGS -i "${src}")
add_custom_target(simulation ALL DEPENDS game)

function(checked_test name)
  if(COMMAND rlc_add_test)
    rlc_add_test(${name} INPUT tests/${name}.rl INCLUDES src tests)
    return()
  endif()
  add_custom_command(OUTPUT ${name}-test
    COMMAND rlc::rlc "${tests}/${name}.rl" -i "${src}" -i "${tests}" -MD -o ${name}-test
    DEPENDS "tests/${name}.rl" DEPFILE ${name}-test.dep VERBATIM)
  add_custom_target(${name} ALL DEPENDS ${name}-test)
  add_test(NAME ${name} COMMAND "${CMAKE_CURRENT_BINARY_DIR}/${name}-test")
endfunction()
checked_test(rules)
checked_test(scoring)
checked_test(drivers)
add_custom_target(check COMMAND "${CMAKE_CTEST_COMMAND}" -R "^rules$" --output-on-failure
  DEPENDS rules USES_TERMINAL)
add_custom_target(check-scores COMMAND "${CMAKE_CTEST_COMMAND}" -R "^scoring$" --output-on-failure
  DEPENDS scoring USES_TERMINAL)

function(fuzz_mode name input)
  if(COMMAND rlc_add_fuzzer)
    rlc_add_fuzzer(${name} INPUT tests/${input}.rl INCLUDES src tests
      RUNS ${FUZZ_RUNS} SEED ${FUZZ_SEED} MAX_LEN ${FUZZ_MAX_LEN})
    return()
  endif()
  set(program "${CMAKE_CURRENT_BINARY_DIR}/${name}-fuzzer")
  # Recompile on each invocation. A failed 0.5.0 link can leave an empty file.
  add_custom_target(${name}
    COMMAND rlc::rlc "${tests}/${input}.rl" -i "${src}" -i "${tests}"
      --fuzzer --clang "${RLC_CLANG}" -o "${program}"
    COMMAND "${program}" -runs=${FUZZ_RUNS} -seed=${FUZZ_SEED}
      -max_len=${FUZZ_MAX_LEN} -len_control=0
    USES_TERMINAL VERBATIM)
endfunction()

if(NOT RLC_CLANG)
  find_program(RLC_CLANG_PATH clang REQUIRED)
  set(RLC_CLANG "${RLC_CLANG_PATH}")
endif()
add_custom_target(check-drivers
  COMMAND "${CMAKE_CTEST_COMMAND}" -R "^drivers$" --output-on-failure
  DEPENDS drivers USES_TERMINAL)
fuzz_mode(fuzz-raw fuzz)
fuzz_mode(fuzz-legal fuzz_legal)
fuzz_mode(fuzz-audit fuzz_audit)
add_custom_target(fuzz DEPENDS fuzz-raw fuzz-legal fuzz-audit)
foreach(mode IN ITEMS raw legal audit)
  add_dependencies(fuzz-${mode} check-drivers)
endforeach()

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
    COMMAND rlc::rlc "${file}" -i "${dir}" --type-checked -o "${CMAKE_CURRENT_BINARY_DIR}/example.mlir"
    VERBATIM)
endforeach()

add_custom_target(clicks
  COMMAND ${tools} SDL_VIDEODRIVER=dummy "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tests/clicks.py"
  VERBATIM)
