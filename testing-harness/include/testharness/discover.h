// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Importing a project's test cases. Every importer reads the project; their cases make its suite. To support
// another kind of test, write an Importer and add it in importers() (discover.cpp).
#pragma once

#include <memory>
#include <string>
#include <vector>

#include "testharness/model.h"

namespace th {

struct Project {
    std::string root;                       // absolute
    std::vector<std::string> files;         // every file, relative, sorted; build trees and SKIP folders left out
};

class Importer {
public:
    virtual ~Importer() = default;
    virtual std::string name() const = 0;
    virtual void find(const Project& p, std::vector<TestCase>& cases, std::vector<std::string>& notes) const = 0;
};

std::unique_ptr<Importer> makeDeclaredImporter();    // testharness.json at the project's top
std::unique_ptr<Importer> makePythonImporter();      // unittest and pytest files, read as text (never imported)
std::unique_ptr<Importer> makeCTestImporter();       // ctest -N in each build tree at the top
std::unique_ptr<Importer> makeScriptImporter();      // test scripts, make test, npm test scripts

bool declaresOnly(const std::string& root);          // testharness.json says "only": true
std::vector<std::string> listFiles(const std::string& root);
std::vector<std::string> buildDirs(const std::string& root);   // build/, build-*, cmake-build-* with a CTestTestfile
std::string readFile(const std::string& path);

// a testing suite's names: testharness.json's "suite" (the full name, "Imagery LogicBank Studio") and "short"
// ("Studio"); else the folder's name made readable (Api_Logic_Client -> Api Logic Client) and, for the short name,
// the full name without "Imagery ". The title is the full name and "Testing Suite".
struct SuiteNames {
    std::string name;                       // short
    std::string title;                      // "... Testing Suite"
};
SuiteNames suiteNames(const std::string& root);
std::string readableName(const std::string& folderName);

// every importer on the folder: a testing suite (throws std::runtime_error when the folder is not there). An empty
// name or title is taken from suiteNames().
Suite importProject(const std::string& folder, const std::string& name = "", const std::string& title = "");

// the applications in a folder, to load as testing suites at once: the folder itself when it is one (it has .git or
// testharness.json), else each folder in it that has .git, testharness.json or test cases. Each one is imported (not
// saved) so its cases can be counted; sorted by name.
std::vector<Suite> scanForSuites(const std::string& parent);

}  // namespace th
