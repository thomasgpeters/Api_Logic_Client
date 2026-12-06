// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Importing a project's test cases. Every importer reads the project; their cases make its suite. To support
// another kind of test, write an Importer and add it in importers() (discover.cpp).
#pragma once

#include <memory>
#include <string>
#include <vector>

#include "testconsole/model.h"

namespace tc {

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

std::unique_ptr<Importer> makeDeclaredImporter();    // testconsole.json at the project's top
std::unique_ptr<Importer> makePythonImporter();      // unittest and pytest files, read as text (never imported)
std::unique_ptr<Importer> makeCTestImporter();       // ctest -N in each build tree at the top
std::unique_ptr<Importer> makeScriptImporter();      // test scripts, make test, npm test scripts

bool declaresOnly(const std::string& root);          // testconsole.json says "only": true
std::vector<std::string> listFiles(const std::string& root);
std::vector<std::string> buildDirs(const std::string& root);   // build/, build-*, cmake-build-* with a CTestTestfile
std::string readFile(const std::string& path);

// every importer on the folder: a suite (throws std::runtime_error when the folder is not there)
Suite importProject(const std::string& folder, const std::string& name = "");

}  // namespace tc
