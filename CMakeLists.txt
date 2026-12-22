cmake_minimum_required(VERSION 3.24)
project(GameGenerationTest LANGUAGES NONE)

set(bin "${CMAKE_CURRENT_SOURCE_DIR}/.venv/bin")
execute_process(COMMAND "${bin}/python" -c
  "from importlib.metadata import version; print(version('rl_language'), version('rl_language_core'))"
  OUTPUT_VARIABLE versions OUTPUT_STRIP_TRAILING_WHITESPACE)
if(NOT versions STREQUAL "0.5.1 0.5.1")
  message(FATAL_ERROR "Install requirements.txt into .venv first (see README.md).")
endif()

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

foreach(name IN ITEMS rules scoring drivers)
  rlc_add_test(${name} INPUT tests/${name}.rl INCLUDES src tests)
endforeach()
add_custom_target(check COMMAND "${CMAKE_CTEST_COMMAND}" -R "^rules$" --output-on-failure
  DEPENDS rules USES_TERMINAL)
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
rlc_add_pygame(play INPUT src/ui.rl INCLUDES src)
add_custom_target(preview
  COMMAND "${CMAKE_COMMAND}" -E copy_if_different play.png preview.png
  DEPENDS play-preview VERBATIM)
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

add_custom_target(clicks
  COMMAND ${tools} SDL_VIDEODRIVER=dummy "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tests/clicks.py"
  VERBATIM)

add_custom_target(web
  COMMAND bash "${CMAKE_CURRENT_SOURCE_DIR}/web/build.sh" "${CMAKE_CURRENT_BINARY_DIR}/web"
  VERBATIM)
add_custom_target(serve
  COMMAND "${bin}/python" -m http.server 8000 --bind 127.0.0.1 --directory "${CMAKE_CURRENT_BINARY_DIR}/web"
  DEPENDS web USES_TERMINAL VERBATIM)

add_custom_target(fuzz-report
  COMMAND ${tools} "${bin}/python" tools/fuzz_report.py "${CMAKE_CURRENT_BINARY_DIR}"
    "${FUZZ_RUNS}" "${FUZZ_SEED}" "${FUZZ_MAX_LEN}" "${RLC_CLANG}"
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
  DEPENDS check-drivers USES_TERMINAL VERBATIM)

add_custom_target(hotseat
  COMMAND ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/examples/hotseat/play.py"
  USES_TERMINAL VERBATIM)
add_custom_target(check-privacy
  COMMAND ${tools} SDL_VIDEODRIVER=dummy "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/examples/hotseat/play.py" --check
  VERBATIM)
add_dependencies(examples-check check-privacy)
