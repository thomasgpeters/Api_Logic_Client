// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testconsole/categories.h"

#include <algorithm>
#include <cctype>
#include <set>

namespace tc {

const std::vector<std::string>& categories() {
    static const std::vector<std::string> list = {"Unit", "UI", "Lint", "Database", "Integration", "End-to-end",
                                                  "Build", "Other"};
    return list;
}

namespace {

struct Rule {
    std::string category;
    std::set<std::string> whole;            // a word equal to one of these
    std::vector<std::string> starts;        // or a word starting with one of these
};

const std::vector<Rule>& rules() {
    static const std::vector<Rule> list = {
        {"Lint", {"lint", "flake8", "pylint", "eslint", "ruff", "mypy", "style", "format", "fmt", "copyright"},
         {"lint", "fblint"}},
        {"End-to-end", {"e2e", "playwright", "selenium", "chromium", "headless", "browser", "cypress", "puppeteer",
                        "endtoend", "acceptance", "smoke"}, {"e2e"}},
        {"UI", {"ui", "gui", "tui", "screen", "view", "views", "widget", "widgets", "xib", "layout", "page", "pages",
                "theme", "themes", "css", "window", "dialog"}, {"widget", "layout", "xib", "theme"}},
        {"Database", {"db", "database", "sql", "sqlite", "postgres", "postgresql", "schema", "migration",
                      "migrations", "ledger", "seed", "records", "query", "queries"},
         {"sql", "sqlite", "postgres", "database", "schema", "migrat"}},
        {"Integration", {"integration", "api", "server", "als", "http", "contract", "live", "service", "services",
                         "client", "rest", "jsonapi", "mcp", "security", "auth", "login"},
         {"integration", "contract", "jsonapi"}},
        {"Build", {"build", "compile", "cmake", "make", "package", "packaging", "installer", "dmg", "release"},
         {"build", "compile", "install"}},
    };
    return list;
}

std::string lower(std::string s) {
    for (auto& ch : s) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    return s;
}

}  // namespace

std::vector<std::string> words(const std::string& text) {
    std::vector<std::string> out;
    std::string word;
    auto flush = [&] { if (!word.empty()) { out.push_back(lower(word)); word.clear(); } };
    for (std::size_t i = 0; i < text.size(); ++i) {
        unsigned char ch = static_cast<unsigned char>(text[i]);
        if (std::isalnum(ch)) {
            // a capital after a lower-case letter or digit starts a word: totalAmount -> total, amount
            if (std::isupper(ch) && i > 0 && (std::islower(static_cast<unsigned char>(text[i - 1])) ||
                                              std::isdigit(static_cast<unsigned char>(text[i - 1]))))
                flush();
            word += static_cast<char>(ch);
        } else {
            flush();
        }
    }
    flush();
    return out;
}

std::string guessCategory(const std::string& name, const std::string& group,
                          const std::vector<std::string>& command, const std::string& kind) {
    std::string text = group + " " + name;
    for (std::size_t i = 1; i < command.size(); ++i) text += " " + command[i];
    const auto found = words(text);
    for (const auto& rule : rules()) {
        for (const auto& w : found) {
            if (rule.whole.count(w)) return rule.category;
            for (const auto& s : rule.starts)
                if (w.rfind(s, 0) == 0) return rule.category;
        }
    }
    if (kind == "unittest" || kind == "pytest" || kind == "ctest") return "Unit";
    if (kind == "make") return "Build";
    return "Other";
}

std::string normalCategory(const std::string& typed) {
    std::string t = lower(typed);
    t.erase(std::remove(t.begin(), t.end(), ' '), t.end());
    std::string bare = t;
    bare.erase(std::remove(bare.begin(), bare.end(), '-'), bare.end());
    if (bare == "e2e") return "End-to-end";
    for (const auto& c : categories()) {
        std::string lc = lower(c);
        std::string lcBare = lc;
        lcBare.erase(std::remove(lcBare.begin(), lcBare.end(), '-'), lcBare.end());
        if (t == lc || bare == lcBare) return c;
    }
    return typed.empty() ? "Other" : typed;
}

}  // namespace tc
