// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Test scripts and build targets: shell scripts whose name says they test (run_tests.sh, test.sh, *_test.sh,
// test_*.sh, verify_*.sh, check_*.sh), `make test` / `make check`, npm's test scripts (test, test:*, e2e*).
#include <regex>

#include "testharness/discover.h"
#include "testharness/store.h"

namespace th {

namespace {

class Scripts : public Importer {
public:
    std::string name() const override { return "scripts"; }

    void find(const Project& p, std::vector<TestCase>& cases, std::vector<std::string>& notes) const override {
        static const std::regex scriptName(
            R"(^(run[_-]tests?|tests?|.*[_-]tests?|test[_-].*|verify[_-].*|check[_-].*)\.sh$)", std::regex::icase);
        for (const auto& path : p.files) {
            auto slash = path.rfind('/');
            std::string base = slash == std::string::npos ? path : path.substr(slash + 1);
            if (!std::regex_match(base, scriptName)) continue;
            TestCase c;
            c.name = path;
            c.group = "scripts";
            c.kind = "script";
            c.command = {"bash", path};
            c.timeout = 3600;
            c.makeId();
            cases.push_back(c);
        }
        std::string makefile = readFile(p.root + "/Makefile");
        static const std::regex target(R"((^|\n)(test|tests|check)\s*:)");
        for (std::sregex_iterator it(makefile.begin(), makefile.end(), target), end; it != end; ++it) {
            TestCase c;
            c.name = "make " + (*it)[2].str();
            c.group = "make";
            c.kind = "make";
            c.command = {"make", (*it)[2].str()};
            c.timeout = 3600;
            c.makeId();
            cases.push_back(c);
        }
        std::string packagePath = p.root + "/package.json";
        auto package = readJson(packagePath, nullptr);
        if (package.is_object() && package.contains("scripts") && package["scripts"].is_object()) {
            for (auto it = package["scripts"].begin(); it != package["scripts"].end(); ++it) {
                const std::string& key = it.key();
                if (key != "test" && key.rfind("test:", 0) != 0 && key.rfind("e2e", 0) != 0) continue;
                TestCase c;
                c.name = "npm run " + key;
                c.group = "npm";
                c.kind = "npm";
                c.command = {"npm", "run", key};
                c.timeout = 3600;
                c.makeId();
                cases.push_back(c);
            }
        } else if (!readFile(packagePath).empty() && !package.is_object()) {
            notes.push_back("package.json could not be read.");
        }
    }
};

}  // namespace

std::unique_ptr<Importer> makeScriptImporter() { return std::make_unique<Scripts>(); }

}  // namespace th
