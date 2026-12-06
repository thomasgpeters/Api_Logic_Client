// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// testconsole: with no arguments the screen; otherwise the command line (cli.h).
#include <string>
#include <vector>

#include "testconsole/cli.h"
#include "testconsole/store.h"
#include "tui/app.h"

int main(int argc, char** argv) {
    tc::Store store;
    if (argc < 2) return tc::tui::run(store);
    std::vector<std::string> args(argv + 1, argv + argc);
    return tc::cli(args, store);
}
