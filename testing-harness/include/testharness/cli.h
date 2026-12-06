// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The command line. With no command the screen opens.
//   testharness                                    the screen (ncurses)
//   testharness import <folder> [--name N] [--title T]   one application as a testing suite (<home>/suites/)
//   testharness scan <folder>                     the applications in a folder, and their cases
//   testharness import-all <folder>               every application in a folder, each a testing suite
//   testharness reimport [suite]                  a suite read from its application again (all when none)
//   testharness list [suite]                      the testing suites, or a suite's cases with their last status
//   testharness run <suite> [--failed | --match TEXT | --category C] [-v]
//   testharness remove <suite>                    forget a testing suite (the application is not touched)
//   testharness banner <text> [--font F]          a FIGlet banner
//   testharness help
#pragma once

#include <string>
#include <vector>

#include "testharness/store.h"

namespace th {

int cli(const std::vector<std::string>& args, const Store& store);

}  // namespace th
