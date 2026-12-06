// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Running test cases: each in its project's folder, without a shell, in a process group of its own (so Stop and a
// timeout end everything it started), its output (stdout and stderr together) kept. The Runner runs a queue of
// them one at a time on a thread of its own, and tells the screen what happens through events.
#pragma once

#include <atomic>
#include <deque>
#include <functional>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

#include "testconsole/model.h"

namespace tc {

constexpr std::size_t kOutputLimit = 200000;     // characters of a case's output kept (the end of it)

// runs one case and waits for it; onOutput gets the output as it arrives; stop (when set) ends it
Result runCase(const TestCase& c, const std::string& root,
               const std::function<void(const std::string&)>& onOutput = nullptr,
               const std::atomic<bool>* stop = nullptr);

struct RunEvent {
    enum Kind { Start, Output, Done, Idle } kind;
    std::string id;
    std::string text;
    Result result;
};

class Runner {
public:
    ~Runner();
    bool start(std::vector<TestCase> cases, std::string root);   // false when busy or nothing to run
    void stop();
    bool busy() const { return busy_; }
    std::string current() const;
    std::vector<RunEvent> takeEvents();                         // what happened since the last call

private:
    void run(std::vector<TestCase> cases, std::string root);
    void post(RunEvent e);
    std::thread thread_;
    std::atomic<bool> busy_{false};
    std::atomic<bool> stop_{false};
    mutable std::mutex mutex_;
    std::deque<RunEvent> events_;
    std::string current_;
};

}  // namespace tc
