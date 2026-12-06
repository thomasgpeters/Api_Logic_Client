// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testharness/store.h"

#include <algorithm>
#include <cctype>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <sstream>

#include <unistd.h>

namespace fs = std::filesystem;

namespace th {

std::string defaultHome() {
    if (const char* env = std::getenv("TESTHARNESS_HOME"); env && *env) return fs::absolute(env).string();
    const char* home = std::getenv("HOME");
    return (fs::path(home ? home : ".") / "ImageryTesting").string();
}

std::string safeName(const std::string& name) {
    std::string out;
    for (unsigned char ch : name)
        out += (std::isalnum(ch) || ch == '.' || ch == '_' || ch == '-' || ch == ' ') ? static_cast<char>(ch) : '_';
    while (!out.empty() && (out.front() == '.' || out.front() == ' ')) out.erase(out.begin());
    while (!out.empty() && (out.back() == '.' || out.back() == ' ')) out.pop_back();
    return out.empty() ? "suite" : out;
}

nlohmann::json readJson(const std::string& path, nlohmann::json fallback) {
    std::ifstream in(path);
    if (!in) return fallback;
    try {
        return nlohmann::json::parse(in);
    } catch (const nlohmann::json::exception&) {
        return fallback;
    }
}

void writeJson(const std::string& path, const nlohmann::json& data) {
    fs::create_directories(fs::path(path).parent_path());
    std::string tmp = path + ".tmp" + std::to_string(::getpid());
    {
        std::ofstream out(tmp, std::ios::trunc);
        out << data.dump(2) << "\n";
    }
    fs::rename(tmp, path);
}

Store::Store(std::string home) : home_(std::move(home)) {}

std::string Store::suitePath(const std::string& name) const {
    return (fs::path(home_) / "suites" / (safeName(name) + ".json")).string();
}

std::string Store::runPath(const std::string& name) const {
    return (fs::path(home_) / "runs" / (safeName(name) + ".json")).string();
}

std::vector<Suite> Store::suites() const {
    std::vector<Suite> found;
    fs::path dir = fs::path(home_) / "suites";
    std::error_code ec;
    if (!fs::is_directory(dir, ec)) return found;
    for (const auto& entry : fs::directory_iterator(dir, ec)) {
        if (entry.path().extension() != ".json") continue;
        auto data = readJson(entry.path().string(), nullptr);
        if (data.is_object() && data.contains("name") && data.contains("root")) found.push_back(data.get<Suite>());
    }
    std::sort(found.begin(), found.end(), [](const Suite& a, const Suite& b) {
        std::string x = a.name, y = b.name;
        std::transform(x.begin(), x.end(), x.begin(), ::tolower);
        std::transform(y.begin(), y.end(), y.begin(), ::tolower);
        return x < y;
    });
    return found;
}

std::optional<Suite> Store::suite(const std::string& name) const {
    auto data = readJson(suitePath(name), nullptr);
    if (!data.is_object()) return std::nullopt;
    return data.get<Suite>();
}

std::optional<Suite> Store::suiteAt(const std::string& root) const {
    for (auto& s : suites())
        if (s.root == root) return s;
    return std::nullopt;
}

std::string Store::saveSuite(const Suite& suite) const {
    std::string path = suitePath(suite.name);
    writeJson(path, suite);
    return path;
}

std::string Store::saveImported(Suite& suite) const {
    // the same application, under its name or another (its folder is the same): keep its categories and results
    std::optional<Suite> before = this->suite(suite.name);
    if (!before)
        for (auto& s : suites())
            if (s.root == suite.root) { before = s; break; }
    if (before) {
        for (const auto& [id, category] : before->categories)
            for (const auto& c : suite.cases)
                if (c.id == id) suite.categories[id] = category;
        if (before->name != suite.name) {
            auto kept = results(before->name);
            removeSuite(before->name);
            if (!kept.empty()) saveResults(suite.name, kept);
        }
    }
    return saveSuite(suite);
}

void Store::renameSuite(const std::string& from, const Suite& suite) const {
    if (from != suite.name) {
        auto kept = results(from);
        removeSuite(from);
        saveResults(suite.name, kept);
    }
    saveSuite(suite);
}

void Store::removeSuite(const std::string& name) const {
    std::error_code ec;
    fs::remove(suitePath(name), ec);
    fs::remove(runPath(name), ec);
}

std::map<std::string, Result> Store::results(const std::string& name) const {
    std::map<std::string, Result> out;
    auto data = readJson(runPath(name), nlohmann::json::object());
    if (data.is_object())
        for (auto it = data.begin(); it != data.end(); ++it) out[it.key()] = it.value().get<Result>();
    return out;
}

void Store::saveResults(const std::string& name, const std::map<std::string, Result>& results) const {
    nlohmann::json data = nlohmann::json::object();
    for (const auto& [id, r] : results) data[id] = r;
    writeJson(runPath(name), data);
}

nlohmann::json Store::settings() const {
    auto data = readJson((fs::path(home_) / "settings.json").string(), nlohmann::json::object());
    return data.is_object() ? data : nlohmann::json::object();
}

void Store::saveSettings(const nlohmann::json& settings) const {
    writeJson((fs::path(home_) / "settings.json").string(), settings);
}

}  // namespace th
