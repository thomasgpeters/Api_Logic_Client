// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// CMake projects: the tests `ctest -N` lists in each build tree at the project's top (build/, build-*,
// cmake-build-*). A CMake project with tests and no build tree yet is noted: build it, then Import again.
#include <array>
#include <cstdio>
#include <filesystem>
#include <regex>
#include <sstream>

#include "testconsole/discover.h"

namespace fs = std::filesystem;

namespace tc {

namespace {

std::string shellQuote(const std::string& s) {
    std::string out = "'";
    for (char ch : s) out += ch == '\'' ? std::string("'\\''") : std::string(1, ch);
    return out + "'";
}

std::string regexEscape(const std::string& s) {
    std::string out;
    for (char ch : s) {
        if (std::string("\\^$.|?*+()[]{}").find(ch) != std::string::npos) out += '\\';
        out += ch;
    }
    return out;
}

class CTest : public Importer {
public:
    std::string name() const override { return "ctest"; }

    void find(const Project& p, std::vector<TestCase>& cases, std::vector<std::string>& notes) const override {
        auto builds = buildDirs(p.root);
        if (builds.empty()) {
            std::string cmake = readFile(p.root + "/CMakeLists.txt");
            if (cmake.find("enable_testing") != std::string::npos || cmake.find("add_test") != std::string::npos)
                notes.push_back("CMake tests not imported: no build tree yet (cmake -S . -B build && cmake --build "
                                "build), then Import again.");
            return;
        }
        static const std::regex line(R"(^\s*Test\s+#\d+:\s+(.+?)\s*$)");
        for (const auto& build : builds) {
            std::string cmd = "cd " + shellQuote(p.root + "/" + build) + " && ctest -N 2>/dev/null";
            FILE* pipe = ::popen(cmd.c_str(), "r");
            if (!pipe) {
                notes.push_back("ctest -N could not run in " + build + ".");
                continue;
            }
            std::string out;
            std::array<char, 4096> buf{};
            while (std::fgets(buf.data(), buf.size(), pipe)) out += buf.data();
            int rc = ::pclose(pipe);
            if (rc != 0 && out.empty()) {
                notes.push_back("ctest is not installed, or failed in " + build + ": its tests are not listed.");
                continue;
            }
            std::istringstream lines(out);
            for (std::string l; std::getline(lines, l);) {
                std::smatch m;
                if (!std::regex_match(l, m, line)) continue;
                TestCase c;
                c.name = m[1];
                c.group = build;
                c.kind = "ctest";
                c.cwd = build;
                c.command = {"ctest", "--output-on-failure", "-R", "^" + regexEscape(c.name) + "$"};
                c.makeId();
                cases.push_back(c);
            }
        }
    }
};

}  // namespace

std::unique_ptr<Importer> makeCTestImporter() { return std::make_unique<CTest>(); }

}  // namespace tc
