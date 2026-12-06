# © 2026 Imagery Business Systems, LLC.
# SPDX-License-Identifier: MIT
#
# Imagery Testing Harness: import any project's test cases, run them from an ncurses screen.
#   cmake -S . -B build && cmake --build build -j && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.16)
project(testharness VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(CURSES_NEED_NCURSES TRUE)
find_package(Curses REQUIRED)
find_package(Threads REQUIRED)

include(cmake/embed_fonts.cmake)
embed_figlet_fonts("${CMAKE_CURRENT_BINARY_DIR}/figlet_fonts.cpp" small smslant standard slant big)

# the core: model, categories, store, importers, runner - no curses (tested on its own)
add_library(testharness_core STATIC
  src/model.cpp
  src/categories.cpp
  src/store.cpp
  src/runner.cpp
  src/figlet.cpp
  ${CMAKE_CURRENT_BINARY_DIR}/figlet_fonts.cpp
  src/discover/discover.cpp
  src/discover/declared.cpp
  src/discover/python.cpp
  src/discover/ctest.cpp
  src/discover/scripts.cpp
)
target_include_directories(testharness_core PUBLIC include third_party)
target_link_libraries(testharness_core PUBLIC Threads::Threads)
target_compile_options(testharness_core PRIVATE -Wall -Wextra)

# the program: the screen and the command line
add_executable(testharness
  src/main.cpp
  src/cli.cpp
  src/tui/theme.cpp
  src/tui/app.cpp
  src/tui/dialogs.cpp
)
target_include_directories(testharness PRIVATE src ${CURSES_INCLUDE_DIRS})
target_link_libraries(testharness PRIVATE testharness_core ${CURSES_LIBRARIES})
target_compile_options(testharness PRIVATE -Wall -Wextra)

# the harness's own tests
enable_testing()
add_executable(testharness_tests tests/test_harness.cpp)
target_link_libraries(testharness_tests PRIVATE testharness_core)
if(NOT APPLE)
  target_link_libraries(testharness_tests PRIVATE util)   # forkpty (on macOS it is in libSystem)
endif()
target_compile_definitions(testharness_tests PRIVATE
  TH_FIXTURES="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures"
  TH_PROGRAM="$<TARGET_FILE:testharness>")
add_dependencies(testharness_tests testharness)
add_test(NAME harness COMMAND testharness_tests)

install(TARGETS testharness RUNTIME DESTINATION bin)
