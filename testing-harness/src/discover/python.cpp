// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Python tests, found by reading the files as text, never by importing them (importing runs a project's code).
// Files: test_*.py and *_test.py.
//   - a class deriving from ...TestCase: each test* method, run with  python3 -m unittest module.Class.method
//   - otherwise (pytest style): module-level test* functions and test* methods of Test* classes, run with pytest
#include <cctype>
#include <regex>
#include <sstream>

#include "testharness/discover.h"

namespace th {

namespace {

bool isTestFile(const std::string& path) {
    auto slash = path.rfind('/');
    std::string base = slash == std::string::npos ? path : path.substr(slash + 1);
    if (base.size() < 4 || base.compare(base.size() - 3, 3, ".py") != 0) return false;
    return base.rfind("test_", 0) == 0 || (base.size() > 8 && base.compare(base.size() - 8, 8, "_test.py") == 0);
}

bool identifier(const std::string& s) {
    if (s.empty() || std::isdigit(static_cast<unsigned char>(s[0]))) return false;
    for (unsigned char ch : s)
        if (!std::isalnum(ch) && ch != '_') return false;
    return true;
}

// (cwd, module) for unittest: from the project's top when every folder is a valid name, else from the file's folder
std::pair<std::string, std::string> moduleTarget(const std::string& path) {
    std::string stem = path.substr(0, path.size() - 3);
    std::vector<std::string> parts;
    std::stringstream s(stem);
    for (std::string part; std::getline(s, part, '/');) parts.push_back(part);
    bool dotted = true;
    for (const auto& part : parts) dotted = dotted && identifier(part);
    if (dotted) {
        std::string module;
        for (const auto& part : parts) module += (module.empty() ? "" : ".") + part;
        return {".", module};
    }
    auto slash = path.rfind('/');
    return {slash == std::string::npos ? "." : path.substr(0, slash), parts.back()};
}

class Python : public Importer {
public:
    std::string name() const override { return "python"; }

    void find(const Project& p, std::vector<TestCase>& cases, std::vector<std::string>& notes) const override {
        static const std::regex classLine(R"(^class\s+([A-Za-z_]\w*)\s*(\((.*)\))?\s*:)");
        static const std::regex methodLine(R"(^\s+(async\s+)?def\s+(test\w*)\s*\()");
        static const std::regex functionLine(R"(^(async\s+)?def\s+(test\w*)\s*\()");
        bool anyPytest = false;
        for (const auto& path : p.files) {
            if (!isTestFile(path)) continue;
            std::string text = readFile(p.root + "/" + path);
            auto [cwd, module] = moduleTarget(path);
            std::string cls;
            bool unittestClass = false, pytestClass = false;
            std::istringstream lines(text);
            for (std::string line; std::getline(lines, line);) {
                if (!line.empty() && line.back() == '\r') line.pop_back();
                std::smatch m;
                if (std::regex_search(line, m, classLine)) {
                    cls = m[1];
                    std::string bases = m[3];
                    unittestClass = bases.find("TestCase") != std::string::npos;
                    pytestClass = !unittestClass && cls.rfind("Test", 0) == 0;
                    continue;
                }
                bool topLevel = !line.empty() && !std::isspace(static_cast<unsigned char>(line[0])) && line[0] != '#'
                                && line[0] != '@' && line[0] != ')' && line[0] != ']' && line[0] != '}';
                if (std::regex_search(line, m, functionLine)) {
                    cls.clear();
                    TestCase c;
                    c.name = m[2];
                    c.group = path;
                    c.kind = "pytest";
                    c.command = {"python3", "-m", "pytest", "-q", path + "::" + std::string(m[2])};
                    c.makeId();
                    cases.push_back(c);
                    anyPytest = true;
                    continue;
                }
                if (topLevel) { cls.clear(); continue; }
                if (!cls.empty() && std::regex_search(line, m, methodLine)) {
                    std::string method = m[2];
                    TestCase c;
                    c.name = cls + "." + method;
                    c.group = path;
                    if (unittestClass) {
                        c.kind = "unittest";
                        c.cwd = cwd;
                        c.command = {"python3", "-m", "unittest", module + "." + cls + "." + method};
                    } else if (pytestClass) {
                        c.kind = "pytest";
                        c.command = {"python3", "-m", "pytest", "-q", path + "::" + cls + "::" + method};
                        anyPytest = true;
                    } else {
                        continue;
                    }
                    c.makeId();
                    cases.push_back(c);
                }
            }
        }
        if (anyPytest) notes.push_back("pytest-style tests run with pytest (python3 -m pip install pytest, if missing).");
    }
};

}  // namespace

std::unique_ptr<Importer> makePythonImporter() { return std::make_unique<Python>(); }

}  // namespace th
