// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The screen (ncurses):
//
//  Imagery Testing Harness   App Builder for FutureBasic Testing Suite   12 pass   1 fail   1 running   5 untested
//      _               ___      _ _    _          App Builder for FutureBasic Testing Suite
//     /_\  _ __ _ __  | _ )_  _(_) |__| |___ _ _  ~/Api_Logic_Client
//    / _ \| '_ \ '_ \ | _ \ || | | / _` / -_) '_| [###########.........] 14 of 19  68%  1:02 /
//   /_/ \_\ .__/ .__/ |___/\_,_|_|_\__,_\___|_|   RUN [=   ] Logic engine: scenarios  8.1s
//  All 19   Unit 5   UI 2   Lint 3   Database 4   Integration 3   End-to-end 2                 categories < >
// +- Testing Suites --+ +- Test cases: 19 (0 selected) ---------------------------------------------------+
// | > App Builder   / | | [ ] |  PASS  |  9.7s  Lint      fblint: the FB sources                            |
// |   Studio        ! | | [ ] |  FAIL  |  3.3s  Lint      Generated pages lint with the runtime             |
// +-------------------+ +---------------------------------------------------------------------------------+
// +- Output: Generated pages lint with the runtime  FAIL  exit 1 ------------------------------------------+
//  [ Test Selected ] [ Test All ] [ Test Failed ] [ Stop ] [ Add Suite ] [ Load Suites ] [ Reload ] ...
//  the status line: each result as it comes (PASS on green, FAIL on red), then the run's counts
//
// Each application is a testing suite (the list on the left; its short name in the FIGlet banner). Each case's
// status is a badge that changes as it runs: RUN (yellow, a spinner), then PASS (green) or FAIL (red); untested is
// white on black. Beside the banner: the suite, and while it runs, a progress bar and the case running. At the end
// of a run the banner says ALL PASSED (green) or N FAILED (red) for a few seconds.
#pragma once

#include "testharness/store.h"

namespace th::tui {

int run(const Store& store);

}  // namespace th::tui
