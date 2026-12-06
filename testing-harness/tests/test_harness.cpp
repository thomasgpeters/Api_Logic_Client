// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The harness's own tests: import, categories, store, run, the command line, and the screen in a pseudo-terminal.
//   ctest --test-dir build --output-on-failure
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <string>
#include <thread>
#include <vector>

#include <poll.h>
#include <sys/wait.h>
#include <unistd.h>
#if defined(__APPLE__)
#include <util.h>
#else
#include <pty.h>
#endif

#include "testharness/categories.h"
#include "testharness/discover.h"
#include "testharness/figlet.h"
#include "testharness/runner.h"
#include "testharness/store.h"

namespace fs = std::filesystem;
using namespace th;

static int failures = 0, checks = 0;

#define CHECK(cond)                                                                                  \
    do {                                                                                             \
        ++checks;                                                                                    \
        if (!(cond)) {                                                                               \
            ++failures;                                                                              \
            std::cerr << __FILE__ << ":" << __LINE__ << ": FAILED: " #cond << "\n";                  \
        }                                                                                            \
    } while (0)

static const std::string kSample = std::string(TH_FIXTURES) + "/sample";

static const TestCase& byName(const Suite& s, const std::string& name) {
    for (const auto& c : s.cases)
        if (c.name == name) return c;
    std::cerr << "no case named " << name << "\n";
    std::exit(1);
}

static bool has(const Suite& s, const std::string& name) {
    return std::any_of(s.cases.begin(), s.cases.end(), [&](const TestCase& c) { return c.name == name; });
}

static std::string tempDir() {
    std::string t = (fs::temp_directory_path() / "testharness-XXXXXX").string();
    std::vector<char> buf(t.begin(), t.end());
    buf.push_back('\0');
    return ::mkdtemp(buf.data());
}

static void testImport() {
    Suite s = importProject(kSample);
    CHECK(s.name == "Sample");
    CHECK(s.fullTitle() == "Imagery Sample Testing Suite");
    std::vector<std::string> kinds;
    for (const auto& c : s.cases)
        if (std::find(kinds.begin(), kinds.end(), c.kind) == kinds.end()) kinds.push_back(c.kind);
    std::sort(kinds.begin(), kinds.end());
    CHECK((kinds == std::vector<std::string>{"declared", "pytest", "script", "unittest"}));
    const auto& u = byName(s, "Sample.test_fails");
    CHECK((u.command == std::vector<std::string>{"python3", "-m", "unittest", "sample_test.Sample.test_fails"}));
    CHECK(u.group == "sample_test.py");
    CHECK(has(s, "test_pytest_function"));
    CHECK(!has(s, "no command"));
    CHECK(std::any_of(s.notes.begin(), s.notes.end(), [](const std::string& n) { return n.find("no command") != std::string::npos; }));
    Suite again = importProject(kSample);
    CHECK(again.cases.size() == s.cases.size());
    for (std::size_t i = 0; i < s.cases.size() && i < again.cases.size(); ++i) CHECK(s.cases[i].id == again.cases[i].id);
    bool threw = false;
    try { importProject(kSample + "/not-there"); } catch (const std::exception&) { threw = true; }
    CHECK(threw);
}

static void testCategories() {
    Suite s = importProject(kSample);
    CHECK(s.categoryOf(byName(s, "declared: lint the sample")) == "Lint");          // declared
    CHECK(s.categoryOf(byName(s, "Sample.test_passes")) == "Unit");                 // a unittest, nothing said
    CHECK(s.categoryOf(byName(s, "Database.test_schema_has_the_table")) == "Database");   // guessed from the words
    CHECK(guessCategory("test_login_page_layout", "tests/ui/test_screens.py", {}, "pytest") == "UI");
    CHECK(guessCategory("run_e2e", "scripts", {"bash", "scripts/run_e2e.sh"}, "script") == "End-to-end");
    CHECK(guessCategory("make check", "make", {"make", "check"}, "make") == "Build");
    CHECK(guessCategory("LedgerTest.testPostsAJournal", "tests/test_ledger.py", {}, "unittest") == "Database");
    CHECK(normalCategory("e2e") == "End-to-end");
    CHECK(normalCategory("end to end") == "End-to-end");
    CHECK(normalCategory("lint") == "Lint");
    CHECK((words("totalAmount_due/inHTML") == std::vector<std::string>{"total", "amount", "due", "in", "html"}));
}

static void testRun() {
    Suite s = importProject(kSample);
    CHECK(runCase(byName(s, "Sample.test_passes"), s.root).status == status::pass);
    Result failed = runCase(byName(s, "Sample.test_fails"), s.root);
    CHECK(failed.status == status::fail);
    CHECK(failed.output.find("fails on purpose") != std::string::npos);
    CHECK(failed.exitCode && *failed.exitCode != 0);
    CHECK(runCase(byName(s, "declared: slow"), s.root).status == status::timeout);
    Result here = runCase(byName(s, "declared: in a folder"), s.root);
    CHECK(here.status == status::pass);
    CHECK(here.output.find("checks") != std::string::npos);
    CHECK(runCase(byName(s, "run_tests.sh"), s.root).status == status::pass);
    TestCase missing = byName(s, "declared: echo");
    missing.command = {"no-such-program-here"};
    Result err = runCase(missing, s.root);
    CHECK(err.status == status::error);
    CHECK(err.output.find("no-such-program-here") != std::string::npos);
}

static std::vector<RunEvent> drain(Runner& r, double seconds) {
    std::vector<RunEvent> all;
    auto end = std::chrono::steady_clock::now() + std::chrono::duration<double>(seconds);
    while (std::chrono::steady_clock::now() < end) {
        for (auto& e : r.takeEvents()) {
            all.push_back(e);
            if (e.kind == RunEvent::Idle) return all;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(20));
    }
    return all;
}

static void testRunner() {
    Suite s = importProject(kSample);
    Runner r;
    CHECK(r.start({byName(s, "declared: echo"), byName(s, "Sample.test_fails")}, s.root));
    auto events = drain(r, 60);
    CHECK(!events.empty() && events.front().kind == RunEvent::Start);
    CHECK(std::any_of(events.begin(), events.end(), [](const RunEvent& e) { return e.kind == RunEvent::Output; }));
    std::vector<std::string> done;
    for (const auto& e : events) if (e.kind == RunEvent::Done) done.push_back(e.result.status);
    CHECK((done == std::vector<std::string>{status::pass, status::fail}));

    TestCase slow = byName(s, "declared: slow");
    slow.timeout = 60;
    Runner stopper;
    stopper.start({slow, byName(s, "declared: echo")}, s.root);
    std::this_thread::sleep_for(std::chrono::milliseconds(500));
    stopper.stop();
    auto stopped = drain(stopper, 15);
    int n = 0;
    for (const auto& e : stopped)
        if (e.kind == RunEvent::Done) { ++n; CHECK(e.result.status == status::stopped); }
    CHECK(n == 1);
}

static void testStore() {
    std::string home = tempDir();
    Store store(home);
    Suite s = importProject(kSample);
    store.saveImported(s);
    CHECK(fs::exists(home + "/suites/Sample.json"));
    auto again = store.suite("Sample");
    CHECK(again && again->cases.size() == s.cases.size());
    // a category set on the screen survives an import
    again->categories[again->cases[0].id] = "Integration";
    store.saveSuite(*again);
    Suite reimported = importProject(kSample);
    store.saveImported(reimported);
    CHECK(store.suite("Sample")->categoryOf(store.suite("Sample")->cases[0]) == "Integration");
    Result r = runCase(s.cases[0], s.root);
    store.saveResults("Sample", {{s.cases[0].id, r}});
    CHECK(store.results("Sample").count(s.cases[0].id) == 1);
    store.removeSuite("Sample");
    CHECK(store.suites().empty());
    // a suite renamed keeps its results; one loaded again from the same folder under another name too
    Suite named = importProject(kSample);
    store.saveImported(named);
    store.saveResults("Sample", {{named.cases[0].id, r}});
    named.name = "Renamed";
    store.renameSuite("Sample", named);
    CHECK(!store.suite("Sample") && store.suite("Renamed"));
    CHECK(store.results("Renamed").count(named.cases[0].id) == 1);
    CHECK(store.suiteAt(named.root) && store.suiteAt(named.root)->name == "Renamed");
    Suite back = importProject(kSample);                    // its default name again
    store.saveImported(back);
    CHECK(store.suites().size() == 1 && store.suite("Sample"));
    CHECK(store.results("Sample").count(named.cases[0].id) == 1);
    fs::remove_all(home);
}

static void testNames() {
    CHECK(readableName("Api_Logic_Client") == "API Logic Client");
    CHECK(readableName("imagery-crm") == "Imagery CRM");
    CHECK(readableName("student-onboarding") == "Student Onboarding");
    auto n = suiteNames(kSample);                           // testharness.json: "suite" and "short"
    CHECK(n.name == "Sample" && n.title == "Imagery Sample Testing Suite");
    std::string home = tempDir();
    fs::create_directories(home + "/imagery-logicbank-studio");
    n = suiteNames(home + "/imagery-logicbank-studio");      // from the folder: "Imagery " left out of the short name
    CHECK(n.name == "Logicbank Studio" && n.title == "Imagery Logicbank Studio Testing Suite");
    Suite s;
    s.name = "Studio";
    CHECK(s.fullTitle() == "Studio Testing Suite");
    fs::remove_all(home);
}

static void testScan() {
    std::string parent = tempDir();
    fs::copy(kSample, parent + "/one", fs::copy_options::recursive);          // tests and testharness.json
    fs::create_directories(parent + "/two/.git");                             // a repository, no tests yet
    fs::create_directories(parent + "/notes");                                // neither: left out
    std::ofstream(parent + "/notes/readme.txt") << "hello\n";
    auto found = scanForSuites(parent);
    CHECK(found.size() == 2);
    if (found.size() == 2) {
        CHECK(found[0].name == "Sample" && !found[0].cases.empty());
        CHECK(found[1].name == "Two" && found[1].cases.empty());
    }
    auto self = scanForSuites(parent + "/one");                              // an application itself: just it
    CHECK(self.size() == 1 && self[0].root == fs::weakly_canonical(parent + "/one").string());
    fs::remove_all(parent);
}

static void testFiglet() {
    auto small = figlet::load("small");
    CHECK(small && small->height() == 5);
    // the same as the figlet program prints (figlet -f small "App Builder")
    const std::vector<std::string> app = {
        "   _               ___      _ _    _",
        "  /_\\  _ __ _ __  | _ )_  _(_) |__| |___ _ _",
        " / _ \\| '_ \\ '_ \\ | _ \\ || | | / _` / -_) '_|",
        "/_/ \\_\\ .__/ .__/ |___/\\_,_|_|_\\__,_\\___|_|",
        "      |_|  |_|",
    };
    if (small) CHECK(small->render("App Builder") == app);
    auto slant = figlet::load("slant");
    const std::vector<std::string> passed = {
        "    ___    __    __       ____  ___   __________ __________",
        "   /   |  / /   / /      / __ \\/   | / ___/ ___// ____/ __ \\",
        "  / /| | / /   / /      / /_/ / /| | \\__ \\\\__ \\/ __/ / / / /",
        " / ___ |/ /___/ /___   / ____/ ___ |___/ /__/ / /___/ /_/ /",
        "/_/  |_/_____/_____/  /_/   /_/  |_/____/____/_____/_____/",
    };
    if (slant) CHECK(slant->render("ALL PASSED") == passed);
    for (const char* f : {"small", "smslant", "standard", "slant", "big"}) CHECK(figlet::load(f).has_value());
    auto names = figlet::fontNames();
    CHECK(std::find(names.begin(), names.end(), "standard") != names.end());
    CHECK(!figlet::load("no-such-font"));
    CHECK(!figlet::Font::parse("not a font"));
}

static int runProgram(const std::vector<std::string>& args, const std::string& home, std::string& out) {
    std::string cmd = "TESTHARNESS_HOME='" + home + "' '" + std::string(TH_PROGRAM) + "'";
    for (const auto& a : args) cmd += " '" + a + "'";
    cmd += " 2>&1";
    FILE* p = ::popen(cmd.c_str(), "r");
    char buf[4096];
    out.clear();
    while (p && std::fgets(buf, sizeof buf, p)) out += buf;
    int rc = p ? ::pclose(p) : -1;
    return WIFEXITED(rc) ? WEXITSTATUS(rc) : -1;
}

static void testCommandLine() {
    std::string home = tempDir(), out;
    CHECK(runProgram({"import", kSample}, home, out) == 0);
    CHECK(out.find("Imagery Sample Testing Suite (Sample):") != std::string::npos);
    CHECK(out.find("Lint: ") != std::string::npos);
    CHECK(runProgram({"list"}, home, out) == 0 && out.find("Sample") != std::string::npos);
    CHECK(runProgram({"run", "Sample", "--match", "Sample.test_"}, home, out) == 1);
    CHECK(out.find("1 pass, 1 fail") != std::string::npos);
    CHECK(runProgram({"run", "Sample", "--failed"}, home, out) == 1);
    CHECK(out.find("0 pass, 1 fail") != std::string::npos);
    CHECK(runProgram({"run", "Sample", "--category", "lint"}, home, out) == 0);
    CHECK(out.find("1 pass, 0 fail") != std::string::npos);
    CHECK(out.find("ALL PASSED") != std::string::npos);                 // plain in a pipe, a banner on a terminal
    CHECK(runProgram({"list", "Sample"}, home, out) == 0 && out.find("FAIL") != std::string::npos);
    CHECK(runProgram({"run", "nothing-here"}, home, out) == 2);
    CHECK(runProgram({"banner", "Studio", "--font", "small"}, home, out) == 0 && out.find("/ __|") != std::string::npos);
    CHECK(runProgram({"banner", "--fonts"}, home, out) == 0 && out.find("slant") != std::string::npos);
    CHECK(runProgram({"scan", std::string(TH_FIXTURES)}, home, out) == 0 && out.find("Imagery Sample Testing Suite") != std::string::npos);
    CHECK(runProgram({"reimport"}, home, out) == 0 && out.find("(Sample)") != std::string::npos);
    std::string home2 = tempDir();
    CHECK(runProgram({"import-all", std::string(TH_FIXTURES)}, home2, out) == 0);
    CHECK(runProgram({"list"}, home2, out) == 0 && out.find("Sample") != std::string::npos);
    fs::remove_all(home2);
    fs::remove_all(home);
}

// --- the screen, in a pseudo-terminal ---

static std::string readFor(int fd, double seconds) {
    std::string out;
    auto end = std::chrono::steady_clock::now() + std::chrono::duration<double>(seconds);
    char buf[65536];
    while (std::chrono::steady_clock::now() < end) {
        pollfd p{fd, POLLIN, 0};
        if (::poll(&p, 1, 100) <= 0) continue;
        ssize_t n = ::read(fd, buf, sizeof buf);
        if (n <= 0) break;
        out.append(buf, static_cast<std::size_t>(n));
    }
    return out;
}

static void testScreen() {
    std::string home = tempDir(), out;
    runProgram({"import", kSample}, home, out);
    winsize ws{40, 150, 0, 0};
    int fd = -1;
    pid_t pid = ::forkpty(&fd, nullptr, nullptr, &ws);
    if (pid == 0) {
        ::setenv("TESTHARNESS_HOME", home.c_str(), 1);
        ::setenv("TERM", "xterm-256color", 1);
        ::execl(TH_PROGRAM, TH_PROGRAM, static_cast<char*>(nullptr));
        ::_exit(127);
    }
    std::string screen = readFor(fd, 2.0);
    CHECK(screen.find("Imagery Testing Harness") != std::string::npos);
    CHECK(screen.find("Test Selected") != std::string::npos);
    CHECK(screen.find("Sample.test_fails") != std::string::npos);
    CHECK(screen.find("untested") != std::string::npos);
    CHECK(screen.find("Lint 1") != std::string::npos);                 // the categories' tabs
    CHECK(screen.find("Testing Suites") != std::string::npos);
    CHECK(screen.find("Imagery Sample Testing Suite") != std::string::npos);
    CHECK(screen.find("|___/\\__,_|_|_|_|") != std::string::npos);    // the banner: "Sample" in FIGlet small
    (void)!::write(fd, ",", 1);                                         // the Settings dialog
    screen = readFor(fd, 1.0);
    CHECK(screen.find("Settings") != std::string::npos && screen.find("Output pane") != std::string::npos);
    (void)!::write(fd, "\x1b", 1);                                      // Esc: unchanged
    readFor(fd, 0.5);
    (void)!::write(fd, "t", 1);                                         // Test All
    screen = readFor(fd, 15.0);
    CHECK(screen.find("PASS") != std::string::npos);
    CHECK(screen.find("FAIL") != std::string::npos);
    CHECK(screen.find("Done:") != std::string::npos);
    CHECK(screen.find("RUN ") != std::string::npos);                    // the spinner while a case runs
    CHECK(screen.find("of 9") != std::string::npos);                    // the progress, and each result announced
    readFor(fd, 0.5);
    (void)!::write(fd, "L", 1);                                         // Load Suites: the folder, then the list
    readFor(fd, 0.5);
    (void)!::write(fd, "\r", 1);
    screen = readFor(fd, 3.0);
    CHECK(screen.find("Load Suites") != std::string::npos && screen.find("loaded") != std::string::npos);
    (void)!::write(fd, "\x1b", 1);
    readFor(fd, 0.5);
    (void)!::write(fd, "q", 1);
    readFor(fd, 1.0);
    int st = 0;
    ::waitpid(pid, &st, 0);
    ::close(fd);
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    Store store(home);
    int pass = 0, fail = 0;
    for (const auto& [id, r] : store.results("Sample")) {
        if (r.status == status::pass) ++pass;
        if (status::failed(r.status)) ++fail;
    }
    CHECK(pass >= 3);
    CHECK(fail >= 2);           // test_fails, and the declared timeout
    fs::remove_all(home);
}

int main() {
    const std::vector<std::pair<const char*, std::function<void()>>> tests = {
        {"import", testImport}, {"categories", testCategories}, {"run", testRun}, {"runner", testRunner},
        {"store", testStore}, {"names", testNames}, {"scan", testScan}, {"figlet", testFiglet},
        {"command line", testCommandLine}, {"screen", testScreen},
    };
    for (const auto& [name, fn] : tests) {
        int before = failures;
        fn();
        std::cout << (failures == before ? "ok    " : "FAIL  ") << name << "\n";
    }
    std::cout << checks << " checks, " << failures << " failed\n";
    return failures ? 1 : 0;
}
