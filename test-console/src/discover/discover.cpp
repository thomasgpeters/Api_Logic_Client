// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testconsole/discover.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <stdexcept>

#include "testconsole/categories.h"

namespace fs = std::filesystem;

namespace tc {

namespace {

const std::set<std::string> kSkipDirs = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "env", ".tox", ".mypy_cache",
    ".pytest_cache", "dist", "site-packages", "third_party", "vendor", ".idea", ".vscode", "_refs", "_scratch",
    "fixtures",     // sample projects a test tool reads, not the project's own tests
};

constexpr std::size_t kMaxFiles = 20000;     // a safety net on a huge tree

bool isBuild(const std::string& name) {
    return name == "build" || name.rfind("build-", 0) == 0 || name.rfind("cmake-build", 0) == 0;
}

bool skipDir(const std::string& name) {
    return kSkipDirs.count(name) || isBuild(name) ||
           (name.size() > 4 && name.compare(name.size() - 4, 4, ".app") == 0);
}

}  // namespace

std::vector<std::string> listFiles(const std::string& root) {
    std::vector<std::string> files;
    std::error_code ec;
    fs::recursive_directory_iterator it(root, fs::directory_options::skip_permission_denied, ec), end;
    for (; it != end && files.size() < kMaxFiles; it.increment(ec)) {
        if (ec) { ec.clear(); continue; }
        const auto& entry = *it;
        std::string name = entry.path().filename().string();
        if (entry.is_directory(ec)) {
            if (skipDir(name) || entry.is_symlink(ec)) it.disable_recursion_pending();
            continue;
        }
        if (entry.is_regular_file(ec)) files.push_back(fs::relative(entry.path(), root, ec).generic_string());
    }
    std::sort(files.begin(), files.end());
    return files;
}

std::vector<std::string> buildDirs(const std::string& root) {
    std::vector<std::string> found;
    std::error_code ec;
    for (const auto& entry : fs::directory_iterator(root, ec)) {
        std::string name = entry.path().filename().string();
        if (entry.is_directory(ec) && isBuild(name) && fs::exists(entry.path() / "CTestTestfile.cmake", ec))
            found.push_back(name);
    }
    std::sort(found.begin(), found.end());
    return found;
}

std::string readFile(const std::string& path) {
    std::ifstream in(path, std::ios::binary);
    std::ostringstream s;
    s << in.rdbuf();
    return s.str();
}

Suite importProject(const std::string& folder, const std::string& name) {
    std::string expanded = folder;
    if (!expanded.empty() && expanded[0] == '~') {
        const char* home = std::getenv("HOME");
        expanded = std::string(home ? home : "") + expanded.substr(1);
    }
    std::error_code ec;
    fs::path root = fs::weakly_canonical(fs::absolute(expanded), ec);
    if (!fs::is_directory(root, ec)) throw std::runtime_error("Not a folder: " + folder);

    Project p{root.string(), listFiles(root.string())};
    std::vector<std::unique_ptr<Importer>> importers;
    importers.push_back(makeDeclaredImporter());
    if (!declaresOnly(p.root)) {
        importers.push_back(makePythonImporter());
        importers.push_back(makeCTestImporter());
        importers.push_back(makeScriptImporter());
    }
    Suite suite;
    suite.root = p.root;
    suite.name = name.empty() ? root.filename().string() : name;
    if (suite.name.empty()) suite.name = p.root;
    suite.imported = nowIso();
    std::set<std::string> seen;
    for (const auto& importer : importers) {
        std::vector<TestCase> found;
        importer->find(p, found, suite.notes);
        for (auto& c : found) {
            if (c.id.empty()) c.makeId();
            if (!seen.insert(c.id).second) continue;
            if (c.category.empty()) c.category = guessCategory(c.name, c.group, c.command, c.kind);
            suite.cases.push_back(std::move(c));
        }
    }
    if (suite.cases.empty())
        suite.notes.push_back("No test cases found. Declare them in testconsole.json at the project's top (README).");
    return suite;
}

}  // namespace tc
