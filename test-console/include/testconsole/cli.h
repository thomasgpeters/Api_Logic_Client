// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The command line. With no command the screen opens.
//   testconsole                                    the screen (ncurses)
//   testconsole import <folder> [--name N]         import a project's test cases into <home>/suites/
//   testconsole list [project]                     the projects, or a project's cases with their last status
//   testconsole run <project> [--failed | --match TEXT | --category C] [-v]
//                                                  run them here, the status of each as it finishes
//   testconsole remove <project>                   forget a project (its folder is not touched)
//   testconsole help
#pragma once

#include <string>
#include <vector>

#include "testconsole/store.h"

namespace tc {

int cli(const std::vector<std::string>& args, const Store& store);

}  // namespace tc
