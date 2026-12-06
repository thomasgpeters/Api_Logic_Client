// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The test case, the result of running one, and a project's suite: plain data (no curses, no processes).
#pragma once

#include <map>
#include <optional>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

namespace th {

// a result's status, as kept in runs/<project>.json
namespace status {
inline const std::string untested = "untested";
inline const std::string running = "running";
inline const std::string pass = "pass";
inline const std::string fail = "fail";
inline const std::string error = "error";       // could not start
inline const std::string timeout = "timeout";
inline const std::string stopped = "stopped";
bool failed(const std::string& s);              // fail, error or timeout
}  // namespace status

struct TestCase {
    std::string name;                     // what the list shows, e.g. "RulesTest.test_total"
    std::vector<std::string> command;     // argv, run without a shell (a script is {"bash", "path"})
    std::string cwd = ".";                // relative to the project's folder
    std::string kind = "declared";        // the importer: unittest, pytest, ctest, script, make, npm, declared
    std::string group;                    // its file or suite
    std::string category;                 // Unit, UI, Lint, Database, Integration, End-to-end, Build, Other
    int timeout = 600;                    // seconds
    std::string id;                       // stable across imports: kind, cwd and command hashed

    void makeId();
};

struct Result {
    std::string status = status::untested;
    double seconds = 0.0;
    std::string output;
    std::string finished;                 // local time, ISO
    std::optional<int> exitCode;
};

// a testing suite: one application's imported test cases (suites/<name>.json, apart from the application).
// name is the short name (the list, the banner: "Studio"); title the full one ("Imagery LogicBank Studio Testing
// Suite"), made from the name when empty.
struct Suite {
    std::string name;
    std::string title;
    std::string root;                     // the project's folder, absolute
    std::string imported;                 // when
    std::vector<std::string> notes;       // what the importers said
    std::vector<TestCase> cases;
    std::map<std::string, std::string> categories;   // case id -> category set on the screen (kept on import)

    std::string categoryOf(const TestCase& c) const;
    std::string fullTitle() const;
};

void to_json(nlohmann::json& j, const TestCase& c);
void from_json(const nlohmann::json& j, TestCase& c);
void to_json(nlohmann::json& j, const Result& r);
void from_json(const nlohmann::json& j, Result& r);
void to_json(nlohmann::json& j, const Suite& s);
void from_json(const nlohmann::json& j, Suite& s);

std::string nowIso();
std::vector<std::string> splitCommand(const std::string& text);   // like a shell's words, no shell features
std::string joinCommand(const std::vector<std::string>& argv);

}  // namespace th
