# © 2026 Imagery Business Systems, LLC.
# SPDX-License-Identifier: MIT
#
# Imagery Test Console: import any project's test cases, run them from an ncurses screen.
#   cmake -S . -B build && cmake --build build -j && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.16)
project(testconsole VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(CURSES_NEED_NCURSES TRUE)
find_package(Curses REQUIRED)
find_package(Threads REQUIRED)

# the core: model, categories, store, importers, runner - no curses (tested on its own)
add_library(testconsole_core STATIC
  src/model.cpp
  src/categories.cpp
  src/store.cpp
  src/runner.cpp
  src/discover/discover.cpp
  src/discover/declared.cpp
  src/discover/python.cpp
  src/discover/ctest.cpp
  src/discover/scripts.cpp
)
target_include_directories(testconsole_core PUBLIC include third_party)
target_link_libraries(testconsole_core PUBLIC Threads::Threads)
target_compile_options(testconsole_core PRIVATE -Wall -Wextra)

# the program: the screen and the command line
add_executable(testconsole
  src/main.cpp
  src/cli.cpp
  src/tui/theme.cpp
  src/tui/app.cpp
  src/tui/dialogs.cpp
)
target_include_directories(testconsole PRIVATE src ${CURSES_INCLUDE_DIRS})
target_link_libraries(testconsole PRIVATE testconsole_core ${CURSES_LIBRARIES})
target_compile_options(testconsole PRIVATE -Wall -Wextra)

# the console's own tests
enable_testing()
add_executable(testconsole_tests tests/test_console.cpp)
target_link_libraries(testconsole_tests PRIVATE testconsole_core)
if(NOT APPLE)
  target_link_libraries(testconsole_tests PRIVATE util)   # forkpty (on macOS it is in libSystem)
endif()
target_compile_definitions(testconsole_tests PRIVATE
  TC_FIXTURES="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures"
  TC_PROGRAM="$<TARGET_FILE:testconsole>")
add_dependencies(testconsole_tests testconsole)
add_test(NAME console COMMAND testconsole_tests)

install(TARGETS testconsole RUNTIME DESTINATION bin)
