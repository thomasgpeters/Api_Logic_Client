// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The screen (ncurses):
//
//  Imagery Test Console  Api_Logic_Client   12 pass   1 fail   1 running   20 untested               theme: dark
//  [ All 34 ] [ Unit 20 ] [ UI 4 ] [ Lint 2 ] [ Database 5 ] [ End-to-end 3 ]               the test suites
// +- Projects ------+ +- Test cases: 34 (3 selected) ---------------------------------------------------------+
// | > Api_Logic_C.. | | [x] |  PASS  |  0.4s  Unit      RulesTest.test_total          tests/test_rules.py       |
// |   imagery-crm ! | | [ ] |  FAIL  |  1.2s  Database  LedgerTest.test_post          tests/test_ledger.py      |
// |                 | | [x] |untested|        Lint      tools/run_lint.sh             scripts                   |
// +-----------------+ +-----------------------------------------------------------------------------------------+
// +- Output: LedgerTest.test_post  FAIL  exit 1 -------------------------------------------------------------+
// | ...                                                                                                     |
// +---------------------------------------------------------------------------------------------------------+
//  [ Test Selected ] [ Test All ] [ Test Failed ] [ Stop ] [ Import ] [ Add Project ] [ Category ] [ Settings ] [ Quit ]
//  the status line
//
// Each case's status is a badge that changes as it runs: RUN (yellow, a spinner), then PASS (green) or FAIL (red);
// untested is white on black. The title bar counts them; the Output pane follows the case under the cursor, live.
#pragma once

#include "testconsole/store.h"

namespace tc::tui {

int run(const Store& store);

}  // namespace tc::tui
