// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Test cases a project declares itself, in testharness.json (or .testharness.json) at its top:
//
//   {
//     "cases": [
//       {"name": "Lint the FB sources", "command": ["python3", "tools/fblint.py", "src"], "category": "Lint"},
//       {"name": "Logic scenarios", "command": "python3 tools/logic_reference.py --test x.sqlite", "timeout": 900,
//        "category": "Database", "cwd": "."}
//     ],
//     "only": false
//   }
//
// A command is a list (argv) or a string (split into words as a shell would, without a shell's features). With
// "only": true the other importers are skipped: the project's list is exactly what it declares.
#include <filesystem>

#include "testharness/categories.h"
#include "testharness/discover.h"
#include "testharness/store.h"

namespace fs = std::filesystem;

namespace th {

namespace {

std::string declaredPath(const std::string& root) {
    for (const char* name : {"testharness.json", ".testharness.json"}) {
        fs::path p = fs::path(root) / name;
        if (fs::exists(p)) return p.string();
    }
    return "";
}

class Declared : public Importer {
public:
    std::string name() const override { return "declared"; }

    void find(const Project& p, std::vector<TestCase>& cases, std::vector<std::string>& notes) const override {
        std::string path = declaredPath(p.root);
        if (path.empty()) return;
        std::string file = fs::path(path).filename().string();
        auto data = readJson(path, nullptr);
        if (!data.is_object()) {
            notes.push_back(file + " could not be read (not JSON).");
            return;
        }
        if (!data.contains("cases") || !data["cases"].is_array()) return;
        int i = 0;
        for (const auto& e : data["cases"]) {
            ++i;
            if (!e.is_object() || !e.contains("command") || e["command"].empty()) {
                notes.push_back(file + ": case " + std::to_string(i) + " has no command; left out.");
                continue;
            }
            TestCase c;
            if (e["command"].is_string()) c.command = splitCommand(e["command"].get<std::string>());
            else if (e["command"].is_array())
                for (const auto& a : e["command"]) c.command.push_back(a.is_string() ? a.get<std::string>() : a.dump());
            if (c.command.empty()) {
                notes.push_back(file + ": case " + std::to_string(i) + " has no command; left out.");
                continue;
            }
            c.name = e.value("name", joinCommand(c.command));
            c.cwd = e.value("cwd", ".");
            c.kind = "declared";
            c.group = e.value("group", "testharness.json");
            c.timeout = e.value("timeout", 600);
            if (e.contains("category") && e["category"].is_string())
                c.category = normalCategory(e["category"].get<std::string>());
            c.makeId();
            cases.push_back(c);
        }
    }
};

}  // namespace

bool declaresOnly(const std::string& root) {
    std::string path = declaredPath(root);
    if (path.empty()) return false;
    auto data = readJson(path, nullptr);
    return data.is_object() && data.value("only", false);
}

std::unique_ptr<Importer> makeDeclaredImporter() { return std::make_unique<Declared>(); }

}  // namespace th
