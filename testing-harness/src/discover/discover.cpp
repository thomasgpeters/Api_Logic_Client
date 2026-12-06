// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testharness/discover.h"

#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <stdexcept>

#include "testharness/categories.h"
#include "testharness/store.h"

namespace fs = std::filesystem;

namespace th {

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

namespace {

fs::path folderPath(const std::string& folder) {
    std::string expanded = folder;
    if (!expanded.empty() && expanded[0] == '~') {
        const char* home = std::getenv("HOME");
        expanded = std::string(home ? home : "") + expanded.substr(1);
    }
    std::error_code ec;
    fs::path root = fs::weakly_canonical(fs::absolute(expanded), ec);
    std::string s = root.string();
    while (s.size() > 1 && s.back() == '/') s.pop_back();
    return fs::path(s);
}

}  // namespace

std::string readableName(const std::string& folderName) {
    static const std::set<std::string> upper = {"api", "crm", "ecm", "ui", "db", "als", "sql", "pdf", "ios", "cli",
                                                "ai", "bpm", "vcp", "erp", "lms", "cdl", "fb"};
    std::string out, word;
    auto flush = [&] {
        if (word.empty()) return;
        std::string lowerWord = word;
        for (auto& ch : lowerWord) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
        if (upper.count(lowerWord)) for (auto& ch : word) ch = static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
        else word[0] = static_cast<char>(std::toupper(static_cast<unsigned char>(word[0])));
        out += (out.empty() ? "" : " ") + word;
        word.clear();
    };
    for (char ch : folderName) {
        if (ch == '_' || ch == '-' || ch == ' ' || ch == '.') flush();
        else word += ch;
    }
    flush();
    return out.empty() ? folderName : out;
}

SuiteNames suiteNames(const std::string& root) {
    std::string full, shortName;
    for (const char* file : {"testharness.json", ".testharness.json"}) {
        auto data = readJson((fs::path(root) / file).string(), nullptr);
        if (!data.is_object()) continue;
        if (data.contains("suite") && data["suite"].is_string()) full = data["suite"].get<std::string>();
        if (data.contains("short") && data["short"].is_string()) shortName = data["short"].get<std::string>();
        break;
    }
    if (full.empty()) full = readableName(fs::path(root).filename().string());
    const std::string suffix = " Testing Suite";
    if (full.size() > suffix.size() && full.compare(full.size() - suffix.size(), suffix.size(), suffix) == 0)
        full.erase(full.size() - suffix.size());
    if (shortName.empty()) shortName = full.rfind("Imagery ", 0) == 0 && full.size() > 8 ? full.substr(8) : full;
    return {shortName, full + suffix};
}

Suite importProject(const std::string& folder, const std::string& name, const std::string& title) {
    std::error_code ec;
    fs::path root = folderPath(folder);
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
    SuiteNames names = suiteNames(p.root);
    suite.name = name.empty() ? names.name : name;
    suite.title = title.empty() ? names.title : title;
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
        suite.notes.push_back("No test cases found. Declare them in testharness.json at the project's top (README).");
    return suite;
}

std::vector<Suite> scanForSuites(const std::string& parent) {
    std::error_code ec;
    fs::path root = folderPath(parent);
    if (!fs::is_directory(root, ec)) throw std::runtime_error("Not a folder: " + parent);
    auto marked = [&](const fs::path& p) {
        return fs::exists(p / ".git", ec) || fs::exists(p / "testharness.json", ec) ||
               fs::exists(p / ".testharness.json", ec);
    };
    std::vector<Suite> found;
    if (marked(root)) {
        found.push_back(importProject(root.string()));
        return found;
    }
    std::vector<fs::path> folders;
    for (const auto& e : fs::directory_iterator(root, ec)) {
        std::string n = e.path().filename().string();
        if (e.is_directory(ec) && !e.is_symlink(ec) && !n.empty() && n[0] != '.' && !skipDir(n))
            folders.push_back(e.path());
    }
    for (const auto& f : folders) {
        Suite s;
        try { s = importProject(f.string()); } catch (const std::exception&) { continue; }
        if (marked(f) || !s.cases.empty()) found.push_back(std::move(s));
    }
    std::sort(found.begin(), found.end(), [](const Suite& a, const Suite& b) { return a.name < b.name; });
    return found;
}

}  // namespace th
