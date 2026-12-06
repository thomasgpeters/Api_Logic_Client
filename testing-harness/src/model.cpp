// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testharness/model.h"

#include <cstdint>
#include <cstdio>
#include <ctime>

namespace th {

bool status::failed(const std::string& s) { return s == fail || s == error || s == timeout; }

void TestCase::makeId() {
    // FNV-1a, 64 bits: the same case gets the same id on every import
    std::uint64_t h = 1469598103934665603ULL;
    auto mix = [&h](const std::string& s) {
        for (unsigned char ch : s) { h ^= ch; h *= 1099511628211ULL; }
        h ^= 0; h *= 1099511628211ULL;
    };
    mix(kind);
    mix(cwd);
    for (const auto& a : command) mix(a);
    char buf[17];
    std::snprintf(buf, sizeof buf, "%016llx", static_cast<unsigned long long>(h));
    id = buf;
}

std::string Suite::categoryOf(const TestCase& c) const {
    auto it = categories.find(c.id);
    if (it != categories.end() && !it->second.empty()) return it->second;
    return c.category.empty() ? "Other" : c.category;
}

template <typename T>
static T get(const nlohmann::json& j, const char* key, T fallback) {
    auto it = j.find(key);
    if (it == j.end() || it->is_null()) return fallback;
    try { return it->get<T>(); } catch (const nlohmann::json::exception&) { return fallback; }
}

void to_json(nlohmann::json& j, const TestCase& c) {
    j = {{"name", c.name}, {"command", c.command}, {"cwd", c.cwd}, {"kind", c.kind}, {"group", c.group},
         {"category", c.category}, {"timeout", c.timeout}, {"id", c.id}};
}

void from_json(const nlohmann::json& j, TestCase& c) {
    c.name = get<std::string>(j, "name", "");
    c.command = get<std::vector<std::string>>(j, "command", {});
    c.cwd = get<std::string>(j, "cwd", ".");
    c.kind = get<std::string>(j, "kind", "declared");
    c.group = get<std::string>(j, "group", "");
    c.category = get<std::string>(j, "category", "");
    c.timeout = get<int>(j, "timeout", 600);
    c.id = get<std::string>(j, "id", "");
    if (c.id.empty()) c.makeId();
}

void to_json(nlohmann::json& j, const Result& r) {
    j = {{"status", r.status}, {"seconds", r.seconds}, {"output", r.output}, {"finished", r.finished}};
    if (r.exitCode) j["exit"] = *r.exitCode; else j["exit"] = nullptr;
}

void from_json(const nlohmann::json& j, Result& r) {
    r.status = get<std::string>(j, "status", status::untested);
    r.seconds = get<double>(j, "seconds", 0.0);
    r.output = get<std::string>(j, "output", "");
    r.finished = get<std::string>(j, "finished", "");
    auto it = j.find("exit");
    if (it != j.end() && it->is_number_integer()) r.exitCode = it->get<int>();
}

void to_json(nlohmann::json& j, const Suite& s) {
    j = {{"name", s.name}, {"title", s.title}, {"root", s.root}, {"imported", s.imported}, {"notes", s.notes},
         {"categories", s.categories}, {"cases", s.cases}};
}

void from_json(const nlohmann::json& j, Suite& s) {
    s.name = get<std::string>(j, "name", "");
    s.title = get<std::string>(j, "title", "");
    s.root = get<std::string>(j, "root", "");
    s.imported = get<std::string>(j, "imported", "");
    s.notes = get<std::vector<std::string>>(j, "notes", {});
    s.categories = get<std::map<std::string, std::string>>(j, "categories", {});
    s.cases.clear();
    if (j.contains("cases") && j["cases"].is_array())
        for (const auto& c : j["cases"]) s.cases.push_back(c.get<TestCase>());
}

std::string Suite::fullTitle() const { return title.empty() ? name + " Testing Suite" : title; }

std::string nowIso() {
    std::time_t t = std::time(nullptr);
    std::tm tm{};
    localtime_r(&t, &tm);
    char buf[32];
    std::strftime(buf, sizeof buf, "%Y-%m-%d %H:%M:%S", &tm);
    return buf;
}

std::vector<std::string> splitCommand(const std::string& text) {
    std::vector<std::string> words;
    std::string word;
    bool inWord = false;
    char quote = 0;
    for (std::size_t i = 0; i < text.size(); ++i) {
        char ch = text[i];
        if (quote) {
            if (ch == quote) quote = 0;
            else if (ch == '\\' && quote == '"' && i + 1 < text.size() && (text[i + 1] == '"' || text[i + 1] == '\\'))
                word += text[++i];
            else word += ch;
        } else if (ch == '\'' || ch == '"') {
            quote = ch;
            inWord = true;
        } else if (ch == '\\' && i + 1 < text.size()) {
            word += text[++i];
            inWord = true;
        } else if (ch == ' ' || ch == '\t' || ch == '\n') {
            if (inWord) { words.push_back(word); word.clear(); inWord = false; }
        } else {
            word += ch;
            inWord = true;
        }
    }
    if (inWord) words.push_back(word);
    return words;
}

std::string joinCommand(const std::vector<std::string>& argv) {
    std::string out;
    for (const auto& a : argv) {
        if (!out.empty()) out += ' ';
        bool plain = !a.empty() && a.find_first_of(" \t\"'\\$`*?;&|<>()") == std::string::npos;
        if (plain) { out += a; continue; }
        out += '\'';
        for (char ch : a) { if (ch == '\'') out += "'\\''"; else out += ch; }
        out += '\'';
    }
    return out;
}

}  // namespace th
