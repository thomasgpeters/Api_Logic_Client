// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Test suites by category: Unit, UI, Lint, Database, Integration, End-to-end, Build, Other.
// A case's category is what the project declares (testharness.json "category"), else what was set on the screen
// (kept in the suite file across imports), else a guess from its file, name and command (categories.cpp's rules:
// the first rule with a matching word wins).
#pragma once

#include <string>
#include <vector>

namespace th {

const std::vector<std::string>& categories();     // in the order the screen shows them

std::vector<std::string> words(const std::string& text);   // CamelCase, snake_case, paths -> lower-case words
std::string guessCategory(const std::string& name, const std::string& group,
                          const std::vector<std::string>& command, const std::string& kind);
std::string normalCategory(const std::string& typed);       // "e2e", "end-to-end" -> "End-to-end"

}  // namespace th
