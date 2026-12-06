// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testharness/cli.h"

#include <cstdio>
#include <iostream>
#include <map>
#include <stdexcept>

#include <unistd.h>

#include "testharness/categories.h"
#include "testharness/discover.h"
#include "testharness/figlet.h"
#include "testharness/runner.h"

namespace th {

namespace {

const char* kUsage =
    "Imagery Testing Harness - one testing suite per application: its test cases imported, run from one screen.\n"
    "\n"
    "  testharness                                    the screen\n"
    "  testharness import <folder> [--name N] [--title T]\n"
    "                                                 load one application as a testing suite\n"
    "  testharness scan <folder>                      the applications in a folder, and their cases\n"
    "  testharness import-all <folder>                load every application in a folder at once\n"
    "  testharness reimport [suite]                   read a suite's application again (every suite when none)\n"
    "  testharness list [suite]                       the testing suites, or a suite's cases\n"
    "  testharness run <suite> [--failed | --match TEXT | --category C] [-v]\n"
    "  testharness remove <suite>                     forget a suite (its application is not touched)\n"
    "  testharness banner <text> [--font F]           a FIGlet banner (fonts: testharness banner --fonts)\n"
    "\n"
    "Kept in $TESTHARNESS_HOME, else ~/ImageryTesting (suites/, runs/, settings.json).\n";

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
    throw std::runtime_error("No testing suite named '" + name + "' (suites: " + (names.empty() ? "none yet" : names) +
                             ").");
}

void printImported(const Suite& suite, const std::string& path) {
    std::map<std::string, int> counts;
    for (const auto& c : suite.cases) counts[suite.categoryOf(c)]++;
    std::cout << suite.fullTitle() << " (" << suite.name << "): " << suite.cases.size() << " test cases -> " << path
              << "\n";
    for (const auto& cat : categories())
        if (counts[cat]) std::cout << "  " << cat << ": " << counts[cat] << "\n";
    for (const auto& note : suite.notes) std::cout << "  note: " << note << "\n";
}

std::string option(const std::vector<std::string>& args, const std::string& name) {
    for (std::size_t i = 1; i + 1 < args.size(); ++i)
        if (args[i] == name) return args[i + 1];
    return "";
}

// a banner in green or red on a terminal; plain text in a pipe
void printBanner(const std::string& text, bool good) {
    bool tty = isatty(STDOUT_FILENO);
    auto font = figlet::load("small");
    if (!font || !tty) { std::cout << text << "\n"; return; }
    std::cout << (good ? "\033[1;32m" : "\033[1;31m");
    for (const auto& l : font->render(text)) std::cout << l << "\n";
    std::cout << "\033[0m";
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
            Suite suite = importProject(args[1], option(args, "--name"), option(args, "--title"));
            printImported(suite, store.saveImported(suite));
            return 0;
        }
        if (cmd == "scan" || cmd == "import-all") {
            if (args.size() < 2) throw std::runtime_error(cmd + ": which folder?");
            auto found = scanForSuites(args[1]);
            if (found.empty()) std::cout << "No applications found in " << args[1] << ".\n";
            for (auto& s : found) {
                if (cmd == "scan") {
                    std::printf("%-26s %4zu cases  %-46s %s\n", s.name.c_str(), s.cases.size(), s.fullTitle().c_str(),
                                s.root.c_str());
                } else if (!s.cases.empty()) {
                    if (auto old = store.suiteAt(s.root)) { s.name = old->name; s.title = old->title; }   // its names kept
                    printImported(s, store.saveImported(s));
                } else {
                    std::cout << s.fullTitle() << ": no test cases, not loaded.\n";
                }
            }
            return 0;
        }
        if (cmd == "reimport") {
            std::vector<Suite> suites;
            if (args.size() >= 2) suites.push_back(suiteOrExit(store, args[1]));
            else suites = store.suites();
            for (const auto& old : suites) {
                Suite s = importProject(old.root, old.name, old.title);
                printImported(s, store.saveImported(s));
            }
            return 0;
        }
        if (cmd == "banner") {
            if (args.size() >= 2 && args[1] == "--fonts") {
                for (const auto& f : figlet::fontNames()) std::cout << f << "\n";
                return 0;
            }
            if (args.size() < 2) throw std::runtime_error("banner: which text?");
            std::string fontName = option(args, "--font");
            auto font = figlet::load(fontName.empty() ? "small" : fontName);
            if (!font) throw std::runtime_error("No FIGlet font named '" + fontName + "'.");
            for (const auto& l : font->render(args[1])) std::cout << l << "\n";
            return 0;
        }
        if (cmd == "list") {
            if (args.size() < 2) {
                for (const auto& s : store.suites())
                    std::printf("%-26s %5zu cases  %-46s %s\n", s.name.c_str(), s.cases.size(), s.fullTitle().c_str(),
                                s.root.c_str());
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
            if (args.size() < 2) throw std::runtime_error("remove: which testing suite?");
            suiteOrExit(store, args[1]);
            store.removeSuite(args[1]);
            std::cout << args[1] << " removed.\n";
            return 0;
        }
        if (cmd == "run") {
            if (args.size() < 2) throw std::runtime_error("run: which testing suite?");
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
            if (!cases.empty()) printBanner(failed ? std::to_string(failed) + " FAILED" : "ALL PASSED", failed == 0);
            return failed ? 1 : 0;
        }
        std::cerr << "Unknown command: " << cmd << "\n\n" << kUsage;
        return 2;
    } catch (const std::exception& e) {
        std::cerr << e.what() << "\n";
        return 2;
    }
}

}  // namespace th
