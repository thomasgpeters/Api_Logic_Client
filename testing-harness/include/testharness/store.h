// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Where the harness keeps things, apart from the applications it tests:
//     <home>/suites/<suite>.json      a testing suite: an application's imported test cases (one file each)
//     <home>/runs/<suite>.json        the last result of each case
//     <home>/settings.json            the Settings dialog's choices, the suite and category shown, the selection
// <home> is $TESTHARNESS_HOME, else ~/ImageryTesting.
#pragma once

#include <map>
#include <optional>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "testharness/model.h"

namespace th {

std::string defaultHome();
std::string safeName(const std::string& name);    // a suite's name as a file name

class Store {
public:
    explicit Store(std::string home = defaultHome());

    const std::string& home() const { return home_; }

    std::vector<Suite> suites() const;
    std::optional<Suite> suite(const std::string& name) const;
    std::optional<Suite> suiteAt(const std::string& root) const;      // the suite loaded from that folder
    std::string saveSuite(const Suite& suite) const;
    std::string saveImported(Suite& suite) const;   // keeps the categories set on the screen for its cases
    void removeSuite(const std::string& name) const;
    void renameSuite(const std::string& from, const Suite& suite) const;   // its results move with it

    std::map<std::string, Result> results(const std::string& name) const;
    void saveResults(const std::string& name, const std::map<std::string, Result>& results) const;

    nlohmann::json settings() const;
    void saveSettings(const nlohmann::json& settings) const;

private:
    std::string suitePath(const std::string& name) const;
    std::string runPath(const std::string& name) const;
    std::string home_;
};

nlohmann::json readJson(const std::string& path, nlohmann::json fallback);
void writeJson(const std::string& path, const nlohmann::json& data);   // atomic: a temporary file renamed

}  // namespace th
