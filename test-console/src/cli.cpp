// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testconsole/cli.h"

#include <cstdio>
#include <iostream>
#include <map>
#include <stdexcept>

#include "testconsole/categories.h"
#include "testconsole/discover.h"
#include "testconsole/runner.h"

namespace tc {

namespace {

const char* kUsage =
    "Imagery Test Console - import any project's test cases and run them.\n"
    "\n"
    "  testconsole                                  the screen\n"
    "  testconsole import <folder> [--name N]       import a project's test cases\n"
    "  testconsole list [project]                   the projects, or a project's cases\n"
    "  testconsole run <project> [--failed | --match TEXT | --category C] [-v]\n"
    "  testconsole remove <project>                 forget a project (its folder is not touched)\n"
    "\n"
    "Kept in $TESTCONSOLE_HOME, else ~/TestConsole (suites/, runs/, settings.json).\n";

std::string lower(std::string s) {
    for (auto& ch : s) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    return s;
}

std::string label(const std::string& status) {
    if (status == status::pass) return "PASS    ";
    if (status == status::fail) return "FAIL    ";
    if (status == status::error) return "ERROR   ";
    if (status == status::timeout) return "TIMEOUT ";
    if (status == status::stopped) return "STOPPED ";
    return "untested";
}

Suite suiteOrExit(const Store& store, const std::string& name) {
    if (auto s = store.suite(name)) return *s;
    std::string names;
    for (const auto& s : store.suites()) names += (names.empty() ? "" : ", ") + s.name;
    throw std::runtime_error("No project named '" + name + "' (projects: " + (names.empty() ? "none yet" : names) + ").");
}

}  // namespace

int cli(const std::vector<std::string>& args, const Store& store) {
    try {
        const std::string cmd = args.empty() ? "help" : args[0];
        if (cmd == "help" || cmd == "--help" || cmd == "-h") {
            std::cout << kUsage;
            return 0;
        }
        if (cmd == "import") {
            if (args.size() < 2) throw std::runtime_error("import: which folder?");
            std::string name;
            for (std::size_t i = 2; i + 1 < args.size(); ++i)
                if (args[i] == "--name") name = args[i + 1];
            Suite suite = importProject(args[1], name);
            std::string path = store.saveImported(suite);
            std::map<std::string, int> counts;
            for (const auto& c : suite.cases) counts[suite.categoryOf(c)]++;
            std::cout << suite.name << ": " << suite.cases.size() << " test cases -> " << path << "\n";
            for (const auto& cat : categories())
                if (counts[cat]) std::cout << "  " << cat << ": " << counts[cat] << "\n";
            for (const auto& note : suite.notes) std::cout << "  note: " << note << "\n";
            return 0;
        }
        if (cmd == "list") {
            if (args.size() < 2) {
                for (const auto& s : store.suites())
                    std::printf("%-30s %5zu cases  %s\n", s.name.c_str(), s.cases.size(), s.root.c_str());
                return 0;
            }
            Suite suite = suiteOrExit(store, args[1]);
            auto results = store.results(suite.name);
            for (const auto& c : suite.cases) {
                auto it = results.find(c.id);
                std::string st = it == results.end() ? status::untested : it->second.status;
                std::printf("%s  %-11s %-9s %-50s %s\n", label(st).c_str(), suite.categoryOf(c).c_str(),
                            c.kind.c_str(), c.name.c_str(), c.group.c_str());
            }
            return 0;
        }
        if (cmd == "remove") {
            if (args.size() < 2) throw std::runtime_error("remove: which project?");
            suiteOrExit(store, args[1]);
            store.removeSuite(args[1]);
            std::cout << args[1] << " removed.\n";
            return 0;
        }
        if (cmd == "run") {
            if (args.size() < 2) throw std::runtime_error("run: which project?");
            Suite suite = suiteOrExit(store, args[1]);
            auto results = store.results(suite.name);
            bool failedOnly = false, verbose = false;
            std::string match, category;
            for (std::size_t i = 2; i < args.size(); ++i) {
                if (args[i] == "--failed") failedOnly = true;
                else if (args[i] == "-v" || args[i] == "--verbose") verbose = true;
                else if (args[i] == "--match" && i + 1 < args.size()) match = lower(args[++i]);
                else if (args[i] == "--category" && i + 1 < args.size()) category = normalCategory(args[++i]);
                else if (args[i] != "--all") throw std::runtime_error("run: unknown option " + args[i]);
            }
            std::vector<TestCase> cases;
            for (const auto& c : suite.cases) {
                auto it = results.find(c.id);
                if (failedOnly && (it == results.end() || !status::failed(it->second.status))) continue;
                if (!match.empty() && lower(c.name).find(match) == std::string::npos &&
                    lower(c.group).find(match) == std::string::npos) continue;
                if (!category.empty() && suite.categoryOf(c) != category) continue;
                cases.push_back(c);
            }
            int failed = 0, i = 0;
            for (const auto& c : cases) {
                std::printf("[%d/%zu] %-11s %s ...", ++i, cases.size(), suite.categoryOf(c).c_str(), c.name.c_str());
                std::fflush(stdout);
                Result r = runCase(c, suite.root);
                results[c.id] = r;
                store.saveResults(suite.name, results);
                std::printf(" %s %.1fs\n", label(r.status).c_str(), r.seconds);
                if (r.status != status::pass) ++failed;
                if (verbose || r.status != status::pass) {
                    std::string out = r.output.size() > 4000 ? r.output.substr(r.output.size() - 4000) : r.output;
                    std::string indented = "    ";
                    for (char ch : out) indented += ch == '\n' ? std::string("\n    ") : std::string(1, ch);
                    std::cout << indented << "\n";
                }
            }
            std::printf("%zu pass, %d fail\n", cases.size() - failed, failed);
            return failed ? 1 : 0;
        }
        std::cerr << "Unknown command: " << cmd << "\n\n" << kUsage;
        return 2;
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 2;
    }
}

}  // namespace tc
