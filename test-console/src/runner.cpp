// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "testconsole/runner.h"

#include <cerrno>
#include <chrono>
#include <csignal>
#include <cstring>
#include <filesystem>

#include <fcntl.h>
#include <poll.h>
#include <sys/wait.h>
#include <unistd.h>

namespace fs = std::filesystem;

namespace tc {

namespace {

using Clock = std::chrono::steady_clock;

double since(Clock::time_point t) { return std::chrono::duration<double>(Clock::now() - t).count(); }

// the case and everything it started (its own process group): TERM, then KILL after three seconds
void killGroup(pid_t pid, int* waitStatus, bool* reaped) {
    ::kill(-pid, SIGTERM);
    auto t = Clock::now();
    while (since(t) < 3.0) {
        if (::waitpid(pid, waitStatus, WNOHANG) == pid) { *reaped = true; break; }
        ::usleep(50000);
    }
    ::kill(-pid, SIGKILL);
    if (!*reaped && ::waitpid(pid, waitStatus, 0) == pid) *reaped = true;
}

}  // namespace

Result runCase(const TestCase& c, const std::string& root, const std::function<void(const std::string&)>& onOutput,
               const std::atomic<bool>* stop) {
    Result result;
    std::string cwd = (fs::path(root) / c.cwd).lexically_normal().string();
    auto started = Clock::now();
    if (c.command.empty()) {
        result.status = status::error;
        result.output = "The case has no command.\n";
        result.finished = nowIso();
        return result;
    }
    int out[2], report[2];
    if (::pipe(out) != 0 || ::pipe(report) != 0) {
        result.status = status::error;
        result.output = std::string("Could not make a pipe: ") + std::strerror(errno) + "\n";
        return result;
    }
    ::fcntl(report[1], F_SETFD, FD_CLOEXEC);   // closed by a successful exec: nothing read means it started
    pid_t pid = ::fork();
    if (pid < 0) {
        result.status = status::error;
        result.output = std::string("Could not start a process: ") + std::strerror(errno) + "\n";
        return result;
    }
    if (pid == 0) {
        ::setsid();                                       // a process group of its own
        ::close(out[0]);
        ::close(report[0]);
        int devnull = ::open("/dev/null", O_RDONLY);
        if (devnull >= 0) ::dup2(devnull, 0);
        ::dup2(out[1], 1);
        ::dup2(out[1], 2);
        ::setenv("PYTHONUNBUFFERED", "1", 0);
        int err = 0;
        if (::chdir(cwd.c_str()) != 0) {
            err = errno;
        } else {
            std::vector<char*> argv;
            for (const auto& a : c.command) argv.push_back(const_cast<char*>(a.c_str()));
            argv.push_back(nullptr);
            ::execvp(argv[0], argv.data());
            err = errno + 1000;                            // + 1000: exec failed, not chdir
        }
        (void)!::write(report[1], &err, sizeof err);
        ::_exit(127);
    }
    ::close(out[1]);
    ::close(report[1]);
    int err = 0;
    ssize_t got = ::read(report[0], &err, sizeof err);
    ::close(report[0]);
    if (got == static_cast<ssize_t>(sizeof err)) {
        int st;
        ::waitpid(pid, &st, 0);
        ::close(out[0]);
        result.status = status::error;
        result.output = err >= 1000
            ? "Could not run " + joinCommand(c.command) + " in " + cwd + ": " + std::strerror(err - 1000) + "\n"
            : "Could not go to the folder " + cwd + ": " + std::strerror(err) + "\n";
        result.finished = nowIso();
        result.seconds = since(started);
        return result;
    }

    std::string output;
    int waitStatus = 0;
    bool reaped = false;
    std::string ended;                                    // stopped or timeout
    bool open = true;
    char buf[8192];
    while (open || !reaped) {
        if (open) {
            pollfd p{out[0], POLLIN, 0};
            int ready = ::poll(&p, 1, 50);
            if (ready > 0) {
                ssize_t n = ::read(out[0], buf, sizeof buf);
                if (n > 0) {
                    std::string text(buf, static_cast<std::size_t>(n));
                    output += text;
                    if (onOutput) onOutput(text);
                } else if (n == 0 || (n < 0 && errno != EINTR && errno != EAGAIN)) {
                    open = false;
                }
            }
        } else {
            ::usleep(20000);
        }
        if (!reaped && ::waitpid(pid, &waitStatus, WNOHANG) == pid) reaped = true;
        if (reaped && open) {
            // the case ended; what it started may still hold the pipe: read what is there, two seconds at most
            auto t = Clock::now();
            while (open && since(t) < 2.0) {
                pollfd p{out[0], POLLIN, 0};
                if (::poll(&p, 1, 50) <= 0) continue;
                ssize_t n = ::read(out[0], buf, sizeof buf);
                if (n <= 0) { open = false; break; }
                std::string text(buf, static_cast<std::size_t>(n));
                output += text;
                if (onOutput) onOutput(text);
            }
            open = false;
        }
        if (!reaped && stop && stop->load()) { ended = status::stopped; killGroup(pid, &waitStatus, &reaped); }
        else if (!reaped && since(started) > c.timeout) { ended = status::timeout; killGroup(pid, &waitStatus, &reaped); }
    }
    ::close(out[0]);
    if (output.size() > kOutputLimit) output = "... (the start is cut)\n" + output.substr(output.size() - kOutputLimit);
    result.seconds = since(started);
    result.finished = nowIso();
    if (WIFEXITED(waitStatus)) result.exitCode = WEXITSTATUS(waitStatus);
    else if (WIFSIGNALED(waitStatus)) result.exitCode = 128 + WTERMSIG(waitStatus);
    if (!ended.empty()) {
        result.status = ended;
        if (ended == status::timeout)
            output += "\n(stopped after " + std::to_string(c.timeout) + " seconds: the case's timeout)\n";
        else
            output += "\n(stopped)\n";
    } else {
        result.status = (WIFEXITED(waitStatus) && WEXITSTATUS(waitStatus) == 0) ? status::pass : status::fail;
    }
    result.output = output;
    return result;
}

Runner::~Runner() {
    stop();
    if (thread_.joinable()) thread_.join();
}

bool Runner::start(std::vector<TestCase> cases, std::string root) {
    if (busy_ || cases.empty()) return false;
    if (thread_.joinable()) thread_.join();
    stop_ = false;
    busy_ = true;
    thread_ = std::thread(&Runner::run, this, std::move(cases), std::move(root));
    return true;
}

void Runner::stop() { stop_ = true; }

std::string Runner::current() const {
    std::lock_guard<std::mutex> lock(mutex_);
    return current_;
}

std::vector<RunEvent> Runner::takeEvents() {
    std::lock_guard<std::mutex> lock(mutex_);
    std::vector<RunEvent> out(events_.begin(), events_.end());
    events_.clear();
    return out;
}

void Runner::post(RunEvent e) {
    std::lock_guard<std::mutex> lock(mutex_);
    events_.push_back(std::move(e));
}

void Runner::run(std::vector<TestCase> cases, std::string root) {
    for (const auto& c : cases) {
        if (stop_) break;
        {
            std::lock_guard<std::mutex> lock(mutex_);
            current_ = c.id;
        }
        post({RunEvent::Start, c.id, "", {}});
        Result r = runCase(c, root, [this, id = c.id](const std::string& text) { post({RunEvent::Output, id, text, {}}); },
                           &stop_);
        post({RunEvent::Done, c.id, "", r});
    }
    {
        std::lock_guard<std::mutex> lock(mutex_);
        current_.clear();
    }
    post({RunEvent::Idle, "", "", {}});
    busy_ = false;
}

}  // namespace tc
