// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// testharness: with no arguments the screen; otherwise the command line (cli.h).
#include <string>
#include <vector>

#include "testharness/cli.h"
#include "testharness/store.h"
#include "tui/app.h"

int main(int argc, char** argv) {
    th::Store store;
    if (argc < 2) return th::tui::run(store);
    std::vector<std::string> args(argv + 1, argv + argc);
    return th::cli(args, store);
}
