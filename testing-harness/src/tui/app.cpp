// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "tui/app.h"

#include <curses.h>

#include <algorithm>
#include <chrono>
#include <clocale>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <map>
#include <optional>
#include <set>
#include <stdexcept>

#include "testharness/categories.h"
#include "testharness/discover.h"
#include "testharness/figlet.h"
#include "testharness/runner.h"
#include "tui/dialogs.h"
#include "tui/theme.h"

namespace th::tui {

namespace {

const std::vector<std::string> kButtons = {"Test Selected", "Test All", "Test Failed", "Stop", "Add Suite",
                                           "Load Suites", "Reload", "Category", "Settings", "Quit"};
// shorter labels for a narrow window
const std::map<std::string, std::string> kShort = {{"Test Selected", "Selected"}, {"Test All", "All"},
                                                   {"Test Failed", "Failed"}, {"Add Suite", "Add"},
                                                   {"Load Suites", "Load"}};
const char* kKeys = "Space select  a all  Enter run one  s selected  t all  f failed  x stop  Left/Right category  "
                    "p add suite  L load suites  i reload  r rename  g category  / filter  , settings  q quit";

// the spinner beside a running case, ASCII (Settings: Spinner)
std::string spinFrame(const std::string& style, int i) {
    if (style == "bounce") {
        static const char* f[] = {"[=   ]", "[ =  ]", "[  = ]", "[   =]", "[  = ]", "[ =  ]"};
        return f[i % 6];
    }
    if (style == "dots") {
        static const char* f[] = {".  ", ".. ", "...", " ..", "  .", "   "};
        return f[i % 6];
    }
    if (style == "pulse") {
        static const char f[] = ".oOo";
        return std::string(1, f[i % 4]);
    }
    static const char f[] = "|/-\\";
    return std::string(1, f[i % 4]);
}

std::string clock(double seconds) {
    int t = static_cast<int>(seconds);
    char buf[16];
    std::snprintf(buf, sizeof buf, "%d:%02d", t / 60, t % 60);
    return buf;
}
constexpr int kBadgeW = 10;
const std::string kAll = "All";

std::string lower(std::string s) {
    for (auto& ch : s) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    return s;
}

std::string fmt(const char* f, double v) {
    char buf[32];
    std::snprintf(buf, sizeof buf, f, v);
    return buf;
}

std::string centre(const std::string& s, int w) {
    if (static_cast<int>(s.size()) >= w) return s.substr(0, static_cast<std::size_t>(w));
    int left = (w - static_cast<int>(s.size())) / 2;
    return std::string(static_cast<std::size_t>(left), ' ') + s +
           std::string(static_cast<std::size_t>(w - left - static_cast<int>(s.size())), ' ');
}

Role badgeRole(const std::string& s) {
    if (s == status::pass) return Role::BadgePass;
    if (status::failed(s)) return Role::BadgeFail;
    if (s == status::running || s == status::stopped) return Role::BadgeRunning;
    return Role::BadgeUntested;
}

Role textRole(const std::string& s) {
    if (s == status::pass) return Role::Pass;
    if (status::failed(s)) return Role::Fail;
    if (s == status::running || s == status::stopped) return Role::Running;
    return Role::Pending;
}

std::string badgeText(const std::string& s, const std::string& frame) {
    if (s == status::pass) return "PASS";
    if (s == status::fail) return "FAIL";
    if (s == status::error) return "ERROR";
    if (s == status::timeout) return "TIMEOUT";
    if (s == status::stopped) return "STOPPED";
    if (s == status::running) return "RUN " + frame;
    return "untested";
}

struct Rect {
    int y = 0, x = 0, h = 0, w = 0;
    bool inside(int my, int mx) const { return my > y && my < y + h - 1 && mx > x && mx < x + w - 1; }
};

class App {
public:
    explicit App(const Store& store);
    void loop();

private:
    // data
    Suite* suite() { return project_ >= 0 && project_ < static_cast<int>(suites_.size()) ? &suites_[static_cast<std::size_t>(project_)] : nullptr; }
    std::vector<const TestCase*> shown();
    Result result(const TestCase& c);
    std::map<std::string, int> categoryCounts();
    std::vector<std::string> tabs();
    std::set<std::string>& checked();
    void say(const std::string& text, bool problem = false) {
        message_ = text;
        messageRole_ = problem ? Role::StatusProblem : Role::Status;
    }
    void flash(const std::string& text, Role role) { message_ = text; messageRole_ = role; }
    std::string spinner() const { return spinFrame(pref("spinner"), spin_); }
    bool celebrating() const { return !celebrate_.empty() && std::chrono::steady_clock::now() < celebrateUntil_; }
    std::vector<std::string> bannerLines(int maxWidth);
    void saveSettings();
    std::string pref(const std::string& key) const;

    // drawing
    void draw();
    void drawTitle(int w);
    void drawBanner(int y, int w, const std::vector<std::string>& lines);
    void drawProgress(int y, int x, int width);
    void drawTabs(int y, int w);
    void drawProjects(const Rect& r);
    void drawCases(const Rect& r);
    void drawOutput(const Rect& r);
    void drawButtons(int y);
    void badge(int y, int x, const std::string& st, int baseAttr, bool onCursor);

    // actions
    bool enabled(const std::string& button);
    void press(const std::string& button);
    void runCases(std::vector<TestCase> cases, const std::string& what);
    bool pump();                                    // true when something changed
    void importFolder(const std::string& folder, const std::string& name = "", const std::string& title = "");
    void addSuite();
    void loadSuites();
    void reloadAll();
    void renameSuite();
    void removeProject();
    void setCategory();
    void settings();
    void pickProject(int i);
    void key(int ch);
    void mouse();

    const Store& store_;
    Palette palette_{"dark"};
    std::map<std::string, std::string> prefs_;
    std::vector<Suite> suites_;
    int project_ = 0;
    std::map<std::string, std::map<std::string, Result>> results_;
    std::map<std::string, std::set<std::string>> checked_;
    std::map<std::string, std::string> live_;          // case id -> output so far, while it runs
    std::string runningSuite_;
    std::chrono::steady_clock::time_point started_;
    int queueTotal_ = 0, queueDone_ = 0;
    bool stopAsked_ = false;
    Runner runner_;
    std::string tab_ = kAll;
    std::string filter_;
    int cursor_ = 0, top_ = 0, outScroll_ = 0;
    std::string focus_ = "cases";                       // projects | cases | buttons
    int button_ = 0;
    std::string message_;
    Role messageRole_ = Role::Status;
    std::chrono::steady_clock::time_point runStarted_;
    std::string celebrate_;                             // ALL PASSED / 3 FAILED, in the banner for a while
    Role celebrateRole_ = Role::Pass;
    std::chrono::steady_clock::time_point celebrateUntil_;
    std::map<std::string, std::optional<figlet::Font>> fonts_;
    int spin_ = 0;
    bool quit_ = false;
    Rect projectsRect_, casesRect_, outputRect_;
    int tabsY_ = 1;
    std::vector<std::pair<int, std::string>> tabXs_;   // x where each tab starts
    std::vector<std::tuple<int, int, int, std::string>> buttonRects_;   // y, x, w, label
};

// --- settings ---

// the FIGlet fonts to choose from: small first (the default), the built-in ones, the system's, then off
std::vector<std::string> bannerChoices() {
    auto names = figlet::fontNames();
    names.erase(std::remove(names.begin(), names.end(), "small"), names.end());
    names.insert(names.begin(), "small");
    names.push_back("off");
    return names;
}

std::vector<Setting> settingList() {
    return {
        {"theme", "Theme", themeNames(), 0},
        {"badges", "Status", {"badges", "text"}, 0},
        {"output", "Output pane", {"medium", "large", "small"}, 0},
        {"kind", "Kind column", {"shown", "hidden"}, 0},
        {"file", "File column", {"shown", "hidden"}, 0},
        {"after", "After a run", {"stay", "go to first failure"}, 0},
        {"banner", "Banner font", bannerChoices(), 0},
        {"spinner", "Spinner", {"line", "bounce", "dots", "pulse"}, 0},
        {"celebrate", "End of a run", {"banner", "status line"}, 0},
    };
}

App::App(const Store& store) : store_(store) {
    auto s = store_.settings();
    for (const auto& setting : settingList()) {
        std::string v = s.value(setting.key, setting.choices[0]);
        prefs_[setting.key] = std::find(setting.choices.begin(), setting.choices.end(), v) != setting.choices.end()
                              ? v : setting.choices[0];
    }
    palette_.apply(prefs_["theme"]);
    suites_ = store_.suites();
    std::string last = s.value("suite", "");
    for (std::size_t i = 0; i < suites_.size(); ++i) {
        if (suites_[i].name == last) project_ = static_cast<int>(i);
        results_[suites_[i].name] = store_.results(suites_[i].name);
    }
    if (s.contains("checked") && s["checked"].is_object())
        for (auto it = s["checked"].begin(); it != s["checked"].end(); ++it)
            if (it.value().is_array())
                for (const auto& id : it.value()) if (id.is_string()) checked_[it.key()].insert(id.get<std::string>());
    tab_ = s.value("category", kAll);
    if (auto* su = suite(); su && !su->notes.empty()) say(su->notes[0]);
}

std::string App::pref(const std::string& key) const {
    auto it = prefs_.find(key);
    return it == prefs_.end() ? "" : it->second;
}

void App::saveSettings() {
    auto s = store_.settings();
    for (const auto& [k, v] : prefs_) s[k] = v;
    s["suite"] = suite() ? suite()->name : "";
    s["category"] = tab_;
    nlohmann::json c = nlohmann::json::object();
    for (const auto& [name, ids] : checked_)
        if (!ids.empty()) c[name] = std::vector<std::string>(ids.begin(), ids.end());
    s["checked"] = c;
    store_.saveSettings(s);
}

std::set<std::string>& App::checked() { return checked_[suite() ? suite()->name : ""]; }

Result App::result(const TestCase& c) {
    if (!suite()) return {};
    auto& m = results_[suite()->name];
    auto it = m.find(c.id);
    return it == m.end() ? Result{} : it->second;
}

std::map<std::string, int> App::categoryCounts() {
    std::map<std::string, int> counts;
    if (auto* s = suite())
        for (const auto& c : s->cases) counts[s->categoryOf(c)]++;
    return counts;
}

std::vector<std::string> App::tabs() {
    std::vector<std::string> list = {kAll};
    auto counts = categoryCounts();
    for (const auto& c : categories()) if (counts[c]) list.push_back(c);
    for (const auto& [c, n] : counts)                      // a category typed in testharness.json
        if (n && std::find(list.begin(), list.end(), c) == list.end()) list.push_back(c);
    return list;
}

std::vector<const TestCase*> App::shown() {
    std::vector<const TestCase*> out;
    auto* s = suite();
    if (!s) return out;
    std::string f = lower(filter_);
    for (const auto& c : s->cases) {
        if (tab_ != kAll && s->categoryOf(c) != tab_) continue;
        if (!f.empty() && lower(c.name).find(f) == std::string::npos && lower(c.group).find(f) == std::string::npos &&
            lower(c.kind).find(f) == std::string::npos) continue;
        out.push_back(&c);
    }
    return out;
}

// --- drawing ---

void App::draw() {
    erase();
    int h, w;
    getmaxyx(stdscr, h, w);
    bkgd(static_cast<chtype>(' ') | static_cast<chtype>(palette_(Role::Text)));
    if (h < 16 || w < 80) {
        put(0, 0, "Make the window at least 80 x 16 (it is " + std::to_string(w) + " x " + std::to_string(h) + ").",
            palette_(Role::Text));
        refresh();
        return;
    }
    drawTitle(w);
    // the banner when the window has room for it: rows for the banner, the rest keeps at least 16
    std::vector<std::string> banner;
    if (pref("banner") != "off" && h >= 30) {
        banner = bannerLines(w - 2);
        if (static_cast<int>(banner.size()) > h - 24) banner.clear();
    }
    int bh = banner.empty() ? 0 : static_cast<int>(banner.size()) + 1;
    if (bh) drawBanner(1, w, banner);
    drawTabs(1 + bh, w);
    int leftW = std::max(18, std::min(30, w / 5));
    int share = pref("output") == "large" ? 9 : pref("output") == "small" ? 4 : 6;
    int outH = std::max(5, (h - 5 - bh) * share / 15);
    int topH = h - 4 - bh - outH - 1;
    projectsRect_ = {2 + bh, 0, topH, leftW};
    casesRect_ = {2 + bh, leftW, topH, w - leftW};
    outputRect_ = {2 + bh + topH, 0, outH, w};
    drawProjects(projectsRect_);
    drawCases(casesRect_);
    drawOutput(outputRect_);
    drawButtons(h - 2);
    put(h - 1, 0, " " + (message_.empty() ? std::string(kKeys) : message_),
        palette_(message_.empty() ? Role::Status : messageRole_), w);
    refresh();
}

void App::drawTitle(int w) {
    put(0, 0, "", palette_(Role::Status), w);
    put(0, 1, "Imagery Testing Harness", palette_(Role::Status) | A_BOLD);
    int x = 27;
    if (auto* s = suite()) {
        std::string t = w >= 120 ? s->fullTitle() : s->name;
        put(0, x, t, palette_(Role::Status));
        x += static_cast<int>(t.size()) + 3;
        int pass = 0, fail = 0, running = 0, untested = 0;
        for (const auto& c : s->cases) {
            auto st = result(c).status;
            if (st == status::pass) ++pass;
            else if (status::failed(st)) ++fail;
            else if (st == status::running) ++running;
            else ++untested;
        }
        for (auto [label, n, role] : {std::tuple<const char*, int, Role>{"pass", pass, Role::BadgePass},
                                      {"fail", fail, Role::BadgeFail}, {"running", running, Role::BadgeRunning},
                                      {"untested", untested, Role::BadgeUntested}}) {
            std::string text = " " + std::to_string(n) + " " + label + " ";
            put(0, x, text, n ? palette_(role) : palette_(Role::Status));
            x += static_cast<int>(text.size()) + 1;
        }
        int room = w - x - 18;
        if (runner_.busy() && room >= 34) drawProgress(0, x, std::min(room, 50));
    }
    std::string theme = "theme: " + palette_.name() + " ";
    put(0, w - static_cast<int>(theme.size()) - 1, theme, palette_(Role::Status));
}

std::vector<std::string> App::bannerLines(int maxWidth) {
    std::string text = celebrating() ? celebrate_ : suite() ? suite()->name : "Imagery Testing";
    for (const std::string& name : {pref("banner"), std::string("small")}) {
        auto it = fonts_.find(name);
        if (it == fonts_.end()) it = fonts_.emplace(name, figlet::load(name)).first;
        if (!it->second) continue;
        auto lines = it->second->render(text);
        std::size_t widest = 0;
        for (const auto& l : lines) widest = std::max(widest, l.size());
        if (static_cast<int>(widest) <= maxWidth && !lines.empty()) return lines;
    }
    return {};
}

// the banner (the suite's short name, or the end of a run) and, beside it, the suite and the run as it goes
void App::drawBanner(int y, int w, const std::vector<std::string>& lines) {
    static const Role rows[] = {Role::Banner1, Role::Banner2, Role::Banner3, Role::Banner4, Role::Banner5,
                                Role::Banner6};
    bool party = celebrating();
    std::size_t widest = 0;
    for (std::size_t i = 0; i < lines.size(); ++i) {
        Role role = party ? celebrateRole_ : rows[i % 6];
        put(y + static_cast<int>(i), 2, lines[i], palette_(role));
        widest = std::max(widest, lines[i].size());
    }
    int x = static_cast<int>(widest) + 6;
    int room = w - x - 2;
    auto* s = suite();
    if (room < 30 || !s) return;
    put(y, x, s->fullTitle(), palette_(Role::Title), room);
    put(y + 1, x, s->root, palette_(Role::Dim), room);
    if (runner_.busy() && runningSuite_ == s->name) {
        drawProgress(y + 2, x, std::min(room, 60));
        std::string current = runner_.current();
        for (const auto& c : s->cases)
            if (c.id == current) {
                double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - started_).count();
                put(y + 3, x, spinner() + " ", palette_(Role::Running));
                put(y + 3, x + static_cast<int>(spinner().size()) + 1, c.name + "  " + fmt("%.1fs", secs),
                    palette_(Role::Running), room - static_cast<int>(spinner().size()) - 1);
            }
    } else {
        int pass = 0, fail = 0, run = 0;
        std::string when;
        for (const auto& c : s->cases) {
            auto r = result(c);
            if (r.status == status::pass) ++pass;
            if (status::failed(r.status)) ++fail;
            if (r.status != status::untested) ++run;
            when = std::max(when, r.finished);
        }
        if (!run) put(y + 2, x, "Not run yet: t tests all " + std::to_string(s->cases.size()) + ".", palette_(Role::Dim), room);
        else {
            std::string line = "Last run: " + std::to_string(pass) + " pass, " + std::to_string(fail) + " fail";
            put(y + 2, x, line, palette_(fail ? Role::Fail : Role::Pass), room);
            if (!when.empty()) put(y + 2, x + static_cast<int>(line.size()), "  " + when, palette_(Role::Dim),
                                   room - static_cast<int>(line.size()));
        }
    }
}

// [##########..........] 7 of 12  58%  0:14, a spinner at its end
void App::drawProgress(int y, int x, int width) {
    int done = std::min(queueDone_, queueTotal_);
    int pct = queueTotal_ ? done * 100 / queueTotal_ : 0;
    std::string tail = " " + std::to_string(std::min(done + 1, queueTotal_)) + " of " + std::to_string(queueTotal_) +
                       "  " + std::to_string(pct) + "%  " +
                       clock(std::chrono::duration<double>(std::chrono::steady_clock::now() - runStarted_).count()) +
                       " " + spinFrame("line", spin_);
    int barW = std::max(6, width - static_cast<int>(tail.size()) - 2);
    int filled = queueTotal_ ? barW * done / queueTotal_ : 0;
    put(y, x, "[", palette_(Role::Text));
    put(y, x + 1, std::string(static_cast<std::size_t>(filled), '#'), palette_(Role::Progress));
    put(y, x + 1 + filled, std::string(static_cast<std::size_t>(barW - filled), '.'), palette_(Role::ProgressEmpty));
    put(y, x + 1 + barW, "]", palette_(Role::Text));
    put(y, x + 2 + barW, tail, palette_(Role::Running));
}

void App::drawTabs(int y, int w) {
    tabsY_ = y;
    tabXs_.clear();
    put(y, 0, "", palette_(Role::Text), w);
    auto counts = categoryCounts();
    int total = suite() ? static_cast<int>(suite()->cases.size()) : 0;
    int x = 1;
    for (const auto& t : tabs()) {
        std::string text = " " + t + " " + std::to_string(t == kAll ? total : counts[t]) + " ";
        if (x + static_cast<int>(text.size()) >= w - 18) break;
        tabXs_.push_back({x, t});
        put(y, x, text, palette_(t == tab_ ? Role::TabOn : Role::Tab));
        x += static_cast<int>(text.size()) + 1;
    }
    put(y, w - 17, " categories < >", palette_(Role::Dim));
}

void App::drawProjects(const Rect& r) {
    frame(r.y, r.x, r.h, r.w, palette_(focus_ == "projects" ? Role::FocusBorder : Role::Border));
    put(r.y, r.x + 2, " Testing Suites ", palette_(Role::Title));
    if (suites_.empty()) {
        put(r.y + 1, r.x + 2, "None yet:", palette_(Role::Dim));
        put(r.y + 2, r.x + 2, "Add Suite (p)", palette_(Role::Dim));
        put(r.y + 3, r.x + 2, "Load Suites (L)", palette_(Role::Dim));
        return;
    }
    for (int i = 0; i < static_cast<int>(suites_.size()) && i < r.h - 2; ++i) {
        const auto& s = suites_[static_cast<std::size_t>(i)];
        bool on = i == project_;
        Role role = on && focus_ == "projects" ? Role::Cursor : on ? Role::CursorDim : Role::Text;
        put(r.y + 1 + i, r.x + 1, std::string(on ? " > " : "   ") + s.name, palette_(role), r.w - 2);
        bool failed = false;
        for (const auto& [id, res] : results_[s.name]) failed = failed || status::failed(res.status);
        if (s.name == runningSuite_ && runner_.busy())
            put(r.y + 1 + i, r.x + r.w - 3, spinFrame("line", spin_), palette_(Role::Running));
        else if (failed) put(r.y + 1 + i, r.x + r.w - 3, "!", palette_(Role::Fail));
    }
}

void App::badge(int y, int x, const std::string& st, int baseAttr, bool onCursor) {
    std::string text = badgeText(st, spinner());
    if (pref("badges") == "badges") put(y, x, centre(text, kBadgeW), palette_(badgeRole(st)));
    else put(y, x, text, onCursor ? baseAttr : palette_(textRole(st)), kBadgeW);
}

void App::drawCases(const Rect& r) {
    auto cases = shown();
    auto* s = suite();
    std::string title = " Test cases: " + std::to_string(cases.size());
    if (s && cases.size() != s->cases.size()) title += " of " + std::to_string(s->cases.size());
    title += " (" + std::to_string(checked().size()) + " selected)";
    if (tab_ != kAll) title += "  category: " + tab_;
    if (!filter_.empty()) title += "  filter: " + filter_;
    title += " ";
    frame(r.y, r.x, r.h, r.w, palette_(focus_ == "cases" ? Role::FocusBorder : Role::Border));
    put(r.y, r.x + 2, title.substr(0, static_cast<std::size_t>(std::max(0, r.w - 4))), palette_(Role::Title));
    int rows = r.h - 2;
    if (cases.empty()) {
        put(r.y + 1, r.x + 2, s ? "No test cases here. Reload (i) reads the application again; All shows every category."
                                : "Add Suite (p): an application's folder, its tests imported. Load Suites (L): many at once.",
            palette_(Role::Dim), r.w - 4);
        return;
    }
    cursor_ = std::max(0, std::min(cursor_, static_cast<int>(cases.size()) - 1));
    if (cursor_ < top_) top_ = cursor_;
    if (cursor_ >= top_ + rows) top_ = cursor_ - rows + 1;
    bool showKind = pref("kind") == "shown", showFile = pref("file") == "shown";
    int xTime = r.x + 7 + kBadgeW, xCat = xTime + 8, xKind = xCat + 12;
    int xName = xKind + (showKind ? 10 : 0);
    int room = r.x + r.w - 2 - xName;
    int nameW = showFile ? std::max(16, room * 3 / 5) : room;
    auto& sel = checked();
    for (int i = 0; i < rows && top_ + i < static_cast<int>(cases.size()); ++i) {
        const TestCase& c = *cases[static_cast<std::size_t>(top_ + i)];
        Result res = result(c);
        int y = r.y + 1 + i;
        bool on = top_ + i == cursor_;
        int base = palette_(on && focus_ == "cases" ? Role::Cursor : on ? Role::CursorDim : Role::Text);
        put(y, r.x + 1, "", base, r.w - 2);
        bool isChecked = sel.count(c.id) > 0;
        put(y, r.x + 2, isChecked ? "[x]" : "[ ]", on ? base : palette_(isChecked ? Role::Checked : Role::Text));
        badge(y, r.x + 6, res.status, base, on);
        if (res.status != status::untested) put(y, xTime, fmt("%5.1fs", res.seconds), base);
        put(y, xCat, s->categoryOf(c).substr(0, 11), on ? base : palette_(Role::Title));
        if (showKind) put(y, xKind, c.kind.substr(0, 9), on ? base : palette_(Role::Dim));
        bool running = res.status == status::running;
        put(y, xName, (running ? "> " : "") + c.name, running && !on ? palette_(Role::Running) : base, nameW);
        if (showFile)
            put(y, xName + nameW + 1, c.group, on ? base : palette_(Role::Dim),
                std::max(0, r.x + r.w - 2 - (xName + nameW + 1)));
    }
}

void App::drawOutput(const Rect& r) {
    auto cases = shown();
    frame(r.y, r.x, r.h, r.w, palette_(Role::Border));
    if (cases.empty() || cursor_ >= static_cast<int>(cases.size())) {
        put(r.y, r.x + 2, " Output ", palette_(Role::Title));
        if (auto* s = suite())
            for (int i = 0; i < static_cast<int>(s->notes.size()) && i < r.h - 2; ++i)
                put(r.y + 1 + i, r.x + 2, s->notes[static_cast<std::size_t>(i)], palette_(Role::Dim), r.w - 4);
        return;
    }
    const TestCase& c = *cases[static_cast<std::size_t>(cursor_)];
    Result res = result(c);
    std::string title = " Output: " + c.name.substr(0, static_cast<std::size_t>(std::max(0, r.w - 50))) + "  ";
    put(r.y, r.x + 2, title, palette_(Role::Title));
    int bx = r.x + 2 + static_cast<int>(title.size());
    put(r.y, bx, centre(badgeText(res.status, spinner()), kBadgeW), palette_(badgeRole(res.status)));
    std::string extra;
    if (res.exitCode && res.status != status::running) extra += "  exit " + std::to_string(*res.exitCode);
    if (!res.finished.empty() && res.status != status::running) extra += "  " + res.finished;
    if (!extra.empty()) put(r.y, bx + kBadgeW, extra + " ", palette_(Role::Title));

    auto it = live_.find(c.id);
    std::string text = it != live_.end() ? it->second : res.output;
    if (text.empty())
        text = "$ (in " + c.cwd + ") " + joinCommand(c.command) + "\n\nNot run yet: Enter runs it.";
    std::vector<std::string> lines;
    std::string line;
    int width = r.w - 4;
    auto push = [&](std::string l) {
        std::string expanded;
        for (char ch : l) expanded += ch == '\t' ? std::string("    ") : std::string(1, ch);
        do {
            lines.push_back(expanded.substr(0, static_cast<std::size_t>(width)));
            expanded = expanded.size() > static_cast<std::size_t>(width) ? expanded.substr(static_cast<std::size_t>(width)) : "";
        } while (!expanded.empty());
    };
    for (char ch : text) {
        if (ch == '\n' || ch == '\r') { push(line); line.clear(); }
        else if (static_cast<unsigned char>(ch) >= 32 || ch == '\t') line += ch;
    }
    if (!line.empty()) push(line);
    int rows = r.h - 2;
    int maxScroll = std::max(0, static_cast<int>(lines.size()) - rows);
    outScroll_ = std::max(0, std::min(outScroll_, maxScroll));
    int end = static_cast<int>(lines.size()) - outScroll_;
    int start = std::max(0, end - rows);
    for (int i = start; i < end; ++i) {
        const auto& l = lines[static_cast<std::size_t>(i)];
        bool bad = l.find("FAIL") != std::string::npos || l.find("Error") != std::string::npos ||
                   l.find("Traceback") != std::string::npos || l.find("error:") != std::string::npos;
        bool good = !bad && (l.rfind("OK", 0) == 0 || l.find("passed") != std::string::npos);
        put(r.y + 1 + i - start, r.x + 2, l, palette_(bad ? Role::Fail : good ? Role::Pass : Role::Text));
    }
    if (outScroll_) put(r.y + r.h - 1, r.x + r.w - 24, " " + std::to_string(outScroll_) + " lines below ",
                        palette_(Role::Dim));
}

void App::drawButtons(int y) {
    buttonRects_.clear();
    int w = getmaxx(stdscr);
    // the widest form that fits: [ Label ], [Label], then the short labels
    auto text = [](const std::string& label, int form) {
        std::string l = form == 2 && kShort.count(label) ? kShort.at(label) : label;
        return form == 0 ? "[ " + l + " ]" : "[" + l + "]";
    };
    int form = 0;
    for (; form < 2; ++form) {
        int total = 0;
        for (const auto& b : kButtons) total += static_cast<int>(text(b, form).size()) + 1;
        if (total < w) break;
    }
    int x = 1;
    for (int i = 0; i < static_cast<int>(kButtons.size()); ++i) {
        const auto& label = kButtons[static_cast<std::size_t>(i)];
        std::string t = text(label, form);
        if (x + static_cast<int>(t.size()) >= w) break;
        Role role = !enabled(label) ? Role::ButtonOff
                    : (focus_ == "buttons" && i == button_) ? Role::ButtonFocus : Role::Button;
        put(y, x, t, palette_(role));
        buttonRects_.emplace_back(y, x, static_cast<int>(t.size()), label);
        x += static_cast<int>(t.size()) + 1;
    }
}

// --- actions ---

bool App::enabled(const std::string& b) {
    bool busy = runner_.busy();
    bool has = suite() && !suite()->cases.empty();
    if (b == "Test Selected" || b == "Test All") return has && !busy;
    if (b == "Test Failed") {
        if (!has || busy) return false;
        for (const auto& c : suite()->cases) if (status::failed(result(c).status)) return true;
        return false;
    }
    if (b == "Stop") return busy;
    if (b == "Reload") return suite() && !busy;
    if (b == "Add Suite" || b == "Load Suites") return !busy;
    if (b == "Category") return !shown().empty();
    return true;
}

void App::press(const std::string& b) {
    if (!enabled(b)) return;
    auto* s = suite();
    if (b == "Test Selected") {
        std::vector<TestCase> cases;
        auto& sel = checked();
        for (const auto* c : shown()) if (sel.count(c->id)) cases.push_back(*c);
        if (cases.empty()) {
            auto list = shown();
            if (!list.empty()) cases.push_back(*list[static_cast<std::size_t>(cursor_)]);
        }
        runCases(cases, "Testing the selected");
    } else if (b == "Test All") {
        std::vector<TestCase> cases;
        for (const auto* c : shown()) cases.push_back(*c);
        runCases(cases, tab_ == kAll ? "Testing all" : "Testing the " + tab_ + " cases");
    } else if (b == "Test Failed") {
        std::vector<TestCase> cases;
        for (const auto& c : s->cases) if (status::failed(result(c).status)) cases.push_back(c);
        runCases(cases, "Testing the failed again");
    } else if (b == "Stop") {
        runner_.stop();
        stopAsked_ = true;
        say("Stopping ...");
    } else if (b == "Reload") {
        importFolder(s->root, s->name, s->title);
    } else if (b == "Add Suite") {
        addSuite();
    } else if (b == "Load Suites") {
        loadSuites();
    } else if (b == "Category") {
        setCategory();
    } else if (b == "Settings") {
        settings();
    } else if (b == "Quit") {
        quit_ = true;
    }
}

void App::runCases(std::vector<TestCase> cases, const std::string& what) {
    auto* s = suite();
    if (!s || cases.empty()) { say("Nothing to run.", true); return; }
    if (runner_.busy()) { say("Tests are running: Stop (x) first.", true); return; }
    auto& results = results_[s->name];
    for (const auto& c : cases) results[c.id] = Result{};
    runningSuite_ = s->name;
    queueTotal_ = static_cast<int>(cases.size());
    queueDone_ = 0;
    stopAsked_ = false;
    runStarted_ = std::chrono::steady_clock::now();
    celebrate_.clear();
    int n = queueTotal_;
    runner_.start(std::move(cases), s->root);
    say(what + ": " + std::to_string(n) + (n == 1 ? " case." : " cases."));
}

bool App::pump() {
    auto& results = results_[runningSuite_];
    auto events = runner_.takeEvents();
    for (auto& e : events) {
        switch (e.kind) {
            case RunEvent::Start:
                live_[e.id].clear();
                results[e.id] = Result{};
                results[e.id].status = status::running;
                started_ = std::chrono::steady_clock::now();
                break;
            case RunEvent::Output:
                live_[e.id] += e.text;
                if (live_[e.id].size() > kOutputLimit) live_[e.id].erase(0, live_[e.id].size() - kOutputLimit);
                break;
            case RunEvent::Done: {
                results[e.id] = e.result;
                live_.erase(e.id);
                ++queueDone_;
                store_.saveResults(runningSuite_, results);
                // each result announced as it comes: PASS on green, FAIL on red
                std::string name;
                if (auto it = std::find_if(suites_.begin(), suites_.end(),
                                           [&](const Suite& x) { return x.name == runningSuite_; }); it != suites_.end())
                    for (const auto& c : it->cases) if (c.id == e.id) name = c.name;
                const auto& st = e.result.status;
                flash(" " + badgeText(st, "") + "  " + name + "  " + fmt("%.1fs", e.result.seconds) + "   (" +
                      std::to_string(queueDone_) + " of " + std::to_string(queueTotal_) + ")",
                      st == status::pass ? Role::BadgePass : status::failed(st) ? Role::BadgeFail : Role::BadgeRunning);
                break;
            }
            case RunEvent::Idle: {
                int pass = 0, fail = 0;
                bool stopped = stopAsked_;
                for (const auto& [id, r] : results) {
                    if (r.status == status::running) results[id].status = status::stopped;
                    if (r.status == status::pass) ++pass;
                    if (status::failed(r.status)) ++fail;
                }
                store_.saveResults(runningSuite_, results);
                double took = std::chrono::duration<double>(std::chrono::steady_clock::now() - runStarted_).count();
                std::string line = std::string(stopped ? "Stopped: " : "Done: ") + std::to_string(pass) + " pass, " +
                                   std::to_string(fail) + " fail in " + clock(took) + " (" + runningSuite_ + ").";
                if (stopped) say(line);
                else flash(" " + line + (fail ? "" : "  All passed."), fail ? Role::BadgeFail : Role::BadgePass);
                // the end of the run in the banner, for a few seconds
                if (pref("celebrate") == "banner") {
                    celebrate_ = stopped ? "STOPPED" : fail ? std::to_string(fail) + " FAILED" : "ALL PASSED";
                    celebrateRole_ = stopped ? Role::Running : fail ? Role::Fail : Role::Pass;
                    celebrateUntil_ = std::chrono::steady_clock::now() + std::chrono::seconds(5);
                }
                if (fail && pref("after") == "go to first failure" && suite() && suite()->name == runningSuite_) {
                    auto list = shown();
                    for (std::size_t i = 0; i < list.size(); ++i)
                        if (status::failed(result(*list[i]).status)) {
                            cursor_ = static_cast<int>(i);
                            outScroll_ = 0;
                            focus_ = "cases";
                            break;
                        }
                }
                break;
            }
        }
    }
    std::string current = runner_.current();
    if (!current.empty()) {
        auto it = results.find(current);
        if (it != results.end() && it->second.status == status::running)
            it->second.seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - started_).count();
    }
    return !events.empty();
}

void App::importFolder(const std::string& folder, const std::string& name, const std::string& title) {
    say("Reading " + folder + " ...");
    draw();
    Suite imported;
    try {
        imported = importProject(folder, name, title);
    } catch (const std::exception& e) {
        say(e.what(), true);
        return;
    }
    store_.saveImported(imported);
    auto it = std::find_if(suites_.begin(), suites_.end(), [&](const Suite& s) { return s.name == imported.name; });
    if (it != suites_.end()) *it = imported;
    else suites_.push_back(imported);
    std::sort(suites_.begin(), suites_.end(), [](const Suite& a, const Suite& b) { return lower(a.name) < lower(b.name); });
    for (std::size_t i = 0; i < suites_.size(); ++i)
        if (suites_[i].name == imported.name) project_ = static_cast<int>(i);
    if (!results_.count(imported.name)) results_[imported.name] = store_.results(imported.name);
    std::set<std::string> ids;
    for (const auto& c : imported.cases) ids.insert(c.id);
    auto& sel = checked();
    for (auto i = sel.begin(); i != sel.end();) i = ids.count(*i) ? std::next(i) : sel.erase(i);
    cursor_ = top_ = 0;
    tab_ = kAll;
    saveSettings();
    say(imported.fullTitle() + ": " + std::to_string(imported.cases.size()) + " test cases." +
        (imported.notes.empty() ? "" : "  " + imported.notes[0]), imported.cases.empty());
}

// one application: its folder, then its names (proposed from testharness.json or the folder)
void App::addSuite() {
    const char* home = std::getenv("HOME");
    auto folder = promptDialog(palette_, "Add Suite", "The application's folder: its test cases become a testing suite.",
                               std::string(home ? home : "") + "/", true, [this] { draw(); });
    if (!folder || folder->empty()) return;
    std::string root;
    SuiteNames names;
    try {
        Suite probe = importProject(*folder);
        root = probe.root;
        names = {probe.name, probe.title};
    } catch (const std::exception& e) {
        say(e.what(), true);
        return;
    }
    for (const auto& old : suites_)
        if (old.root == root) names = {old.name, old.fullTitle()};      // loaded already: its names kept
    auto name = promptDialog(palette_, "Add Suite", "Its short name (the list and the banner):", names.name, false,
                             [this] { draw(); });
    if (!name) return;
    auto title = promptDialog(palette_, "Add Suite", "Its full name:", names.title, false, [this] { draw(); });
    if (!title) return;
    importFolder(root, name->empty() ? names.name : *name, title->empty() ? names.title : *title);
}

// many applications at once: the folder that holds them, then a list to tick
void App::loadSuites() {
    std::string start;
    if (auto* s = suite()) start = std::filesystem::path(s->root).parent_path().string() + "/";
    else if (const char* home = std::getenv("HOME")) start = std::string(home) + "/";
    auto folder = promptDialog(palette_, "Load Suites", "The folder that holds your applications (each one a suite):",
                               start, true, [this] { draw(); });
    if (!folder || folder->empty()) return;
    say("Looking for applications in " + *folder + " ...");
    draw();
    std::vector<Suite> found;
    try {
        found = scanForSuites(*folder);
    } catch (const std::exception& e) {
        say(e.what(), true);
        return;
    }
    if (found.empty()) { say("No applications in " + *folder + ".", true); return; }
    std::vector<std::string> rows, marks;
    std::vector<bool> ticked;
    std::size_t nameW = 0;
    for (auto& f : found) {
        for (const auto& old : suites_)
            if (old.root == f.root) { f.name = old.name; f.title = old.title; }    // a loaded suite keeps its names
        nameW = std::max(nameW, f.name.size());
    }
    for (const auto& f : found) {
        bool loaded = std::any_of(suites_.begin(), suites_.end(), [&](const Suite& x) { return x.root == f.root; });
        std::string n = f.name + std::string(nameW + 2 - f.name.size(), ' ');
        rows.push_back(n + fmt("%4.0f", static_cast<double>(f.cases.size())) + " cases   " +
                       std::filesystem::path(f.root).filename().string());
        marks.push_back(loaded ? "loaded" : f.cases.empty() ? "no tests" : "");
        ticked.push_back(!loaded && !f.cases.empty());
    }
    if (!checklistDialog(palette_, "Load Suites", std::to_string(found.size()) + " applications in " + *folder,
                         rows, marks, ticked, [this] { draw(); }))
        return;
    int n = 0, total = static_cast<int>(std::count(ticked.begin(), ticked.end(), true));
    for (std::size_t i = 0; i < found.size(); ++i) {
        if (!ticked[i]) continue;
        ++n;
        say("Loading " + std::to_string(n) + " of " + std::to_string(total) + ": " + found[i].fullTitle() + "  " +
            spinFrame("line", n));
        draw();
        importFolder(found[i].root, found[i].name, found[i].title);
    }
    if (total) flash(" Loaded " + std::to_string(total) + (total == 1 ? " testing suite." : " testing suites."),
                     Role::BadgePass);
}

// every suite read from its application again
void App::reloadAll() {
    if (runner_.busy() || suites_.empty()) return;
    auto list = suites_;
    int n = 0;
    for (const auto& s : list) {
        say("Reloading " + std::to_string(++n) + " of " + std::to_string(list.size()) + ": " + s.name + " ...");
        draw();
        importFolder(s.root, s.name, s.title);
    }
    flash(" Reloaded " + std::to_string(list.size()) + " testing suites.", Role::BadgePass);
}

void App::renameSuite() {
    auto* s = suite();
    if (!s || runner_.busy()) return;
    auto name = promptDialog(palette_, "Rename Suite", "Its short name (the list and the banner):", s->name, false,
                             [this] { draw(); });
    if (!name || name->empty()) return;
    auto title = promptDialog(palette_, "Rename Suite", "Its full name:", s->fullTitle(), false, [this] { draw(); });
    if (!title) return;
    if (*name != s->name && std::any_of(suites_.begin(), suites_.end(), [&](const Suite& x) { return x.name == *name; })) {
        say("There is a suite named " + *name + " already.", true);
        return;
    }
    std::string old = s->name;
    s->name = *name;
    s->title = *title;
    store_.renameSuite(old, *s);
    if (old != s->name) {
        results_[s->name] = results_[old];
        results_.erase(old);
        checked_[s->name] = checked_[old];
        checked_.erase(old);
    }
    saveSettings();
    say("Renamed: " + s->fullTitle() + ".");
}


void App::removeProject() {
    auto* s = suite();
    if (!s || runner_.busy()) return;
    if (!confirmDialog(palette_, "Remove Suite", "Remove " + s->fullTitle() + "? (the application is not touched)",
                       [this] { draw(); }))
        return;
    std::string name = s->name;
    store_.removeSuite(name);
    suites_.erase(suites_.begin() + project_);
    results_.erase(name);
    checked_.erase(name);
    project_ = std::max(0, project_ - 1);
    saveSettings();
    say(name + " removed.");
}

void App::setCategory() {
    auto cases = shown();
    if (cases.empty()) return;
    auto* s = suite();
    // the selected cases shown, else the case under the cursor
    std::vector<const TestCase*> targets;
    for (const auto* c : cases) if (checked().count(c->id)) targets.push_back(c);
    if (targets.empty()) targets.push_back(cases[static_cast<std::size_t>(cursor_)]);
    std::string intro = targets.size() == 1 ? "The category of " + targets[0]->name
                                            : "The category of the " + std::to_string(targets.size()) + " selected";
    auto chosen = pickDialog(palette_, "Category", intro, categories(), s->categoryOf(*targets[0]), [this] { draw(); });
    if (!chosen) return;
    for (const auto* c : targets) s->categories[c->id] = *chosen;
    store_.saveSuite(*s);
    say(std::to_string(targets.size()) + (targets.size() == 1 ? " case" : " cases") + " now in " + *chosen +
        " (kept when the suite is reloaded).");
}

void App::settings() {
    auto list = settingList();
    for (auto& s : list) {
        auto it = std::find(s.choices.begin(), s.choices.end(), pref(s.key));
        s.chosen = it == s.choices.end() ? 0 : static_cast<std::size_t>(it - s.choices.begin());
    }
    auto apply = [this](const std::vector<Setting>& l) {
        for (const auto& s : l) prefs_[s.key] = s.choices[s.chosen];
        palette_.apply(prefs_["theme"]);
    };
    auto sample = [this](int y, int x) {
        bool badges = prefs_["badges"] == "badges";
        for (const auto& st : {status::pass, status::fail, status::untested, status::running}) {
            std::string text = badgeText(st, spinFrame(prefs_["spinner"], 0));
            if (badges) put(y, x, centre(text, kBadgeW), palette_(badgeRole(st)));
            else put(y, x, text, palette_(textRole(st)), kBadgeW);
            x += kBadgeW + 1;
        }
    };
    if (settingsDialog(palette_, list, [this] { draw(); }, apply, sample)) {
        saveSettings();
        say("Settings saved.");
    } else {
        say("Settings unchanged.");
    }
}

void App::pickProject(int i) {
    if (i < 0 || i >= static_cast<int>(suites_.size()) || i == project_) return;
    project_ = i;
    cursor_ = top_ = outScroll_ = 0;
    filter_.clear();
    tab_ = kAll;
    say(suite()->notes.empty() ? "" : suite()->notes[0]);
    saveSettings();
}

void App::key(int ch) {
    auto cases = shown();
    int rows = std::max(1, casesRect_.h - 2);
    auto moveTab = [this](int d) {
        auto t = tabs();
        auto it = std::find(t.begin(), t.end(), tab_);
        int i = it == t.end() ? 0 : static_cast<int>(it - t.begin());
        tab_ = t[static_cast<std::size_t>((i + d + static_cast<int>(t.size())) % static_cast<int>(t.size()))];
        cursor_ = top_ = outScroll_ = 0;
        saveSettings();
    };
    switch (ch) {
        case 'q': case 'Q': quit_ = true; return;
        case '\t': focus_ = focus_ == "projects" ? "cases" : focus_ == "cases" ? "buttons" : "projects"; return;
        case KEY_BTAB: focus_ = focus_ == "projects" ? "buttons" : focus_ == "cases" ? "projects" : "cases"; return;
        case ',': case KEY_F(2): press("Settings"); return;
        case 's': press("Test Selected"); return;
        case 't': press("Test All"); return;
        case 'f': press("Test Failed"); return;
        case 'x': press("Stop"); return;
        case 'i': press("Reload"); return;
        case 'I': reloadAll(); return;
        case 'p': press("Add Suite"); return;
        case 'L': press("Load Suites"); return;
        case 'r': renameSuite(); return;
        case 'g': press("Category"); return;
        case 'D': removeProject(); return;
        case '<': moveTab(-1); return;
        case '>': moveTab(1); return;
        case '[': case KEY_SR: outScroll_ += 5; return;
        case ']': case KEY_SF: outScroll_ = std::max(0, outScroll_ - 5); return;
        case '/': {
            auto typed = promptDialog(palette_, "Filter", "Show the cases whose name, file or kind contains:", filter_,
                                      false, [this] { draw(); });
            if (typed) { filter_ = *typed; cursor_ = top_ = 0; }
            return;
        }
        default: break;
    }
    if (focus_ == "buttons") {
        int n = static_cast<int>(kButtons.size());
        if (ch == KEY_LEFT || ch == 'h') button_ = (button_ - 1 + n) % n;
        else if (ch == KEY_RIGHT || ch == 'l') button_ = (button_ + 1) % n;
        else if (ch == '\n' || ch == '\r' || ch == ' ' || ch == KEY_ENTER) press(kButtons[static_cast<std::size_t>(button_)]);
        return;
    }
    if (focus_ == "projects") {
        if (ch == KEY_UP || ch == 'k') pickProject(project_ - 1);
        else if (ch == KEY_DOWN || ch == 'j') pickProject(project_ + 1);
        else if (ch == KEY_RIGHT || ch == '\n' || ch == '\r' || ch == KEY_ENTER) focus_ = "cases";
        return;
    }
    switch (ch) {
        case KEY_UP: case 'k': --cursor_; outScroll_ = 0; break;
        case KEY_DOWN: case 'j': ++cursor_; outScroll_ = 0; break;
        case KEY_PPAGE: cursor_ -= rows; break;
        case KEY_NPAGE: cursor_ += rows; break;
        case KEY_HOME: cursor_ = 0; break;
        case KEY_END: cursor_ = static_cast<int>(cases.size()) - 1; break;
        case KEY_LEFT: moveTab(-1); return;
        case KEY_RIGHT: moveTab(1); return;
        case ' ':
            if (!cases.empty()) {
                auto& sel = checked();
                const auto& id = cases[static_cast<std::size_t>(cursor_)]->id;
                if (!sel.erase(id)) sel.insert(id);
                ++cursor_;
                saveSettings();
            }
            break;
        case 'a': for (const auto* c : cases) checked().insert(c->id); saveSettings(); break;
        case 'n': for (const auto* c : cases) checked().erase(c->id); saveSettings(); break;
        case '\n': case '\r': case KEY_ENTER:
            if (!cases.empty()) {
                const auto* c = cases[static_cast<std::size_t>(cursor_)];
                runCases({*c}, "Testing " + c->name);
            }
            break;
        default: break;
    }
    cursor_ = cases.empty() ? 0 : std::max(0, std::min(cursor_, static_cast<int>(cases.size()) - 1));
}

void App::mouse() {
    MEVENT ev;
    if (getmouse(&ev) != OK) return;
    bool wheelUp = ev.bstate & BUTTON4_PRESSED;
#ifdef BUTTON5_PRESSED
    bool wheelDown = ev.bstate & BUTTON5_PRESSED;
#else
    bool wheelDown = false;
#endif
    bool click = ev.bstate & (BUTTON1_CLICKED | BUTTON1_PRESSED | BUTTON1_DOUBLE_CLICKED);
    bool doubleClick = ev.bstate & BUTTON1_DOUBLE_CLICKED;
    for (const auto& [y, x, w, label] : buttonRects_)
        if (click && ev.y == y && ev.x >= x && ev.x < x + w) {
            focus_ = "buttons";
            button_ = static_cast<int>(std::find(kButtons.begin(), kButtons.end(), label) - kButtons.begin());
            press(label);
            return;
        }
    if (click && ev.y == tabsY_) {
        for (std::size_t i = 0; i < tabXs_.size(); ++i) {
            int end = i + 1 < tabXs_.size() ? tabXs_[i + 1].first : 100000;
            if (ev.x >= tabXs_[i].first && ev.x < end - 1) {
                tab_ = tabXs_[i].second;
                cursor_ = top_ = outScroll_ = 0;
                saveSettings();
                return;
            }
        }
    }
    if (projectsRect_.inside(ev.y, ev.x) && click) {
        focus_ = "projects";
        pickProject(ev.y - projectsRect_.y - 1);
    } else if (casesRect_.inside(ev.y, ev.x)) {
        auto cases = shown();
        if (wheelUp) cursor_ = std::max(0, cursor_ - 3);
        else if (wheelDown) cursor_ = std::min(static_cast<int>(cases.size()) - 1, cursor_ + 3);
        else if (click) {
            focus_ = "cases";
            int i = top_ + ev.y - casesRect_.y - 1;
            if (i >= 0 && i < static_cast<int>(cases.size())) {
                cursor_ = i;
                outScroll_ = 0;
                if (ev.x <= casesRect_.x + 4) {                    // the checkbox
                    auto& sel = checked();
                    if (!sel.erase(cases[static_cast<std::size_t>(i)]->id)) sel.insert(cases[static_cast<std::size_t>(i)]->id);
                    saveSettings();
                } else if (doubleClick) {
                    runCases({*cases[static_cast<std::size_t>(i)]}, "Testing " + cases[static_cast<std::size_t>(i)]->name);
                }
            }
        }
    } else if (outputRect_.inside(ev.y, ev.x)) {
        if (wheelUp) outScroll_ += 3;
        else if (wheelDown) outScroll_ = std::max(0, outScroll_ - 3);
    }
}

void App::loop() {
    curs_set(0);
    mousemask(ALL_MOUSE_EVENTS, nullptr);
    mouseinterval(200);
    keypad(stdscr, TRUE);
    timeout(100);
    bool dirty = true;
    while (!quit_) {
        bool busy = runner_.busy();
        if (pump()) dirty = true;
        if (busy) { ++spin_; dirty = true; }
        if (!celebrate_.empty() && !celebrating()) { celebrate_.clear(); dirty = true; }
        if (dirty) { draw(); dirty = false; }
        int ch = getch();
        if (ch == ERR) { dirty = dirty || busy; continue; }
        dirty = true;
        if (ch == KEY_MOUSE) mouse();
        else if (ch == KEY_RESIZE) continue;
        else key(ch);
    }
    if (runner_.busy()) runner_.stop();
    saveSettings();
}

}  // namespace

int run(const Store& store) {
    std::setlocale(LC_ALL, "");
    setenv("ESCDELAY", "25", 0);
    initscr();
    cbreak();
    noecho();
    nonl();
    if (has_colors()) start_color();
    int code = 0;
    try {
        App app(store);
        app.loop();
    } catch (const std::exception& e) {
        endwin();
        std::fprintf(stderr, "testharness: %s\n", e.what());
        return 1;
    }
    endwin();
    return code;
}

}  // namespace th::tui
