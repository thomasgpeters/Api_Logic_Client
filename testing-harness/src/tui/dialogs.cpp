// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "tui/dialogs.h"

#include <curses.h>

#include <algorithm>
#include <cstdlib>
#include <filesystem>

namespace fs = std::filesystem;

namespace th::tui {

void put(int y, int x, const std::string& text, int attr, int width) {
    int h, w;
    getmaxyx(stdscr, h, w);
    if (y < 0 || y >= h || x >= w || x < 0) return;
    int room = width < 0 ? w - x : std::min(width, w - x);
    if (room <= 0) return;
    std::string s = text.substr(0, static_cast<std::size_t>(room));
    if (width >= 0 && static_cast<int>(s.size()) < room) s.append(static_cast<std::size_t>(room) - s.size(), ' ');
    attron(attr);
    mvaddnstr(y, x, s.c_str(), room);   // the bottom-right cell may refuse: nothing to do about it
    attroff(attr);
}

void fill(int y, int x, int h, int w, int attr) {
    for (int r = 0; r < h; ++r) put(y + r, x, "", attr, w);
}

void frame(int y, int x, int h, int w, int attr) {
    if (h < 2 || w < 2) return;
    std::string edge = "+" + std::string(static_cast<std::size_t>(w - 2), '-') + "+";
    put(y, x, edge, attr);
    put(y + h - 1, x, edge, attr);
    for (int r = 1; r < h - 1; ++r) {
        put(y + r, x, "|", attr);
        put(y + r, x + w - 1, "|", attr);
    }
}

namespace {

struct Box {
    int y, x, h, w;
};

// the box centred, with its shadow, its frame and its title
Box openBox(const Palette& p, int h, int w, const std::string& title) {
    int sh, sw;
    getmaxyx(stdscr, sh, sw);
    w = std::min(w, sw - 4);
    h = std::min(h, sh - 2);
    Box b{std::max(1, (sh - h) / 2), std::max(2, (sw - w) / 2), h, w};
    fill(b.y + 1, b.x + 2, b.h, b.w, p(Role::Shadow));
    fill(b.y, b.x, b.h, b.w, p(Role::Dialog));
    frame(b.y, b.x, b.h, b.w, p(Role::Dialog));
    std::string t = " " + title + " ";
    put(b.y, b.x + (b.w - static_cast<int>(t.size())) / 2, t, p(Role::DialogTitle));
    return b;
}

// the buttons at the box's foot, right-aligned; returns their x
std::vector<int> drawButtons(const Palette& p, const Box& b, const std::vector<std::string>& labels, int focused) {
    std::vector<int> xs;
    int x = b.x + b.w - 2;
    for (int i = static_cast<int>(labels.size()) - 1; i >= 0; --i) x -= static_cast<int>(labels[i].size()) + 5;
    for (std::size_t i = 0; i < labels.size(); ++i) {
        std::string text = "[ " + labels[i] + " ]";
        put(b.y + b.h - 2, x, text, static_cast<int>(i) == focused ? p(Role::DialogCursor) : p(Role::Button));
        xs.push_back(x);
        x += static_cast<int>(text.size()) + 1;
    }
    return xs;
}

int buttonAt(const Box& b, const std::vector<std::string>& labels, const std::vector<int>& xs, int my, int mx) {
    if (my != b.y + b.h - 2) return -1;
    for (std::size_t i = 0; i < labels.size(); ++i)
        if (mx >= xs[i] && mx < xs[i] + static_cast<int>(labels[i].size()) + 4) return static_cast<int>(i);
    return -1;
}

bool mouseAt(int& my, int& mx, bool& clicked) {
    MEVENT ev;
    if (getmouse(&ev) != OK) return false;
    my = ev.y;
    mx = ev.x;
    clicked = (ev.bstate & (BUTTON1_CLICKED | BUTTON1_PRESSED | BUTTON1_RELEASED | BUTTON1_DOUBLE_CLICKED)) != 0;
    return true;
}

bool isEnter(int ch) { return ch == '\n' || ch == '\r' || ch == KEY_ENTER; }

struct Modal {     // keys wait for the user while a dialog is open
    Modal() { timeout(-1); }
    ~Modal() { timeout(100); }
};

}  // namespace

bool settingsDialog(const Palette& palette, std::vector<Setting>& settings, const std::function<void()>& behind,
                    const std::function<void(const std::vector<Setting>&)>& onChange,
                    const std::function<void(int y, int x)>& sample) {
    Modal modal;
    const auto before = settings;
    const std::vector<std::string> buttons = {"OK", "Cancel"};
    int row = 0;
    const int rows = static_cast<int>(settings.size()) + 2;     // the settings, then OK, Cancel
    for (;;) {
        behind();
        Box b = openBox(palette, static_cast<int>(settings.size()) + 9, 64, "Settings");
        put(b.y + 1, b.x + 3, "Up / Down choose, Left / Right change, Enter OK, Esc", palette(Role::Dialog));
        for (int i = 0; i < static_cast<int>(settings.size()); ++i) {
            const auto& s = settings[static_cast<std::size_t>(i)];
            bool on = i == row;
            int attr = on ? palette(Role::DialogCursor) : palette(Role::Dialog);
            put(b.y + 3 + i, b.x + 2, "", attr, b.w - 4);
            put(b.y + 3 + i, b.x + 3, std::string(on ? "> " : "  ") + s.label, attr);
            put(b.y + 3 + i, b.x + 24, "< " + s.choices[s.chosen] + " >", on ? attr : palette(Role::DialogValue));
        }
        put(b.y + 4 + static_cast<int>(settings.size()), b.x + 3, "Status:", palette(Role::Dialog));
        sample(b.y + 4 + static_cast<int>(settings.size()), b.x + 11);
        auto xs = drawButtons(palette, b, buttons, row - static_cast<int>(settings.size()));
        refresh();

        int ch = getch();
        int change = 0;
        bool enter = false;
        if (ch == KEY_MOUSE) {
            int my, mx;
            bool clicked;
            if (!mouseAt(my, mx, clicked) || !clicked) continue;
            int hit = buttonAt(b, buttons, xs, my, mx);
            if (hit >= 0) { row = static_cast<int>(settings.size()) + hit; enter = true; }
            else if (my >= b.y + 3 && my < b.y + 3 + static_cast<int>(settings.size()) && mx > b.x && mx < b.x + b.w) {
                row = my - b.y - 3;
                change = (mx < b.x + 26) ? -1 : 1;
            }
        } else if (ch == KEY_UP || ch == 'k') row = (row - 1 + rows) % rows;
        else if (ch == KEY_DOWN || ch == 'j' || ch == '\t') row = (row + 1) % rows;
        else if (ch == KEY_LEFT || ch == 'h') change = -1;
        else if (ch == KEY_RIGHT || ch == 'l' || ch == ' ') change = 1;
        else if (isEnter(ch)) enter = true;
        else if (ch == 27) { row = rows - 1; enter = true; }

        if (change && row < static_cast<int>(settings.size())) {
            auto& s = settings[static_cast<std::size_t>(row)];
            s.chosen = (s.chosen + s.choices.size() + static_cast<std::size_t>(change == 1 ? 1 : s.choices.size() - 1))
                       % s.choices.size();
            onChange(settings);
        } else if (enter) {
            if (row < static_cast<int>(settings.size())) { row = static_cast<int>(settings.size()); continue; }
            if (row == static_cast<int>(settings.size())) return true;
            settings = before;
            onChange(settings);
            return false;
        }
    }
}

std::optional<std::string> pickDialog(const Palette& palette, const std::string& title, const std::string& intro,
                                      const std::vector<std::string>& options, const std::string& current,
                                      const std::function<void()>& behind) {
    Modal modal;
    int row = 0;
    for (std::size_t i = 0; i < options.size(); ++i)
        if (options[i] == current) row = static_cast<int>(i);
    const int n = static_cast<int>(options.size());
    for (;;) {
        behind();
        Box b = openBox(palette, n + 6, 46, title);
        put(b.y + 1, b.x + 3, intro, palette(Role::Dialog), b.w - 6);
        for (int i = 0; i < n; ++i) {
            bool on = i == row;
            int attr = on ? palette(Role::DialogCursor) : palette(Role::Dialog);
            put(b.y + 3 + i, b.x + 2, std::string(on ? " > " : "   ") + options[static_cast<std::size_t>(i)] +
                (options[static_cast<std::size_t>(i)] == current ? "  (now)" : ""), attr, b.w - 4);
        }
        refresh();
        int ch = getch();
        if (ch == KEY_MOUSE) {
            int my, mx;
            bool clicked;
            if (mouseAt(my, mx, clicked) && clicked && my >= b.y + 3 && my < b.y + 3 + n && mx > b.x && mx < b.x + b.w)
                return options[static_cast<std::size_t>(my - b.y - 3)];
        } else if (ch == KEY_UP || ch == 'k') row = (row - 1 + n) % n;
        else if (ch == KEY_DOWN || ch == 'j' || ch == '\t') row = (row + 1) % n;
        else if (isEnter(ch) || ch == ' ') return options[static_cast<std::size_t>(row)];
        else if (ch == 27) return std::nullopt;
    }
}

bool checklistDialog(const Palette& palette, const std::string& title, const std::string& intro,
                     const std::vector<std::string>& rows, const std::vector<std::string>& marks,
                     std::vector<bool>& ticked, const std::function<void()>& behind) {
    Modal modal;
    const auto before = ticked;
    const std::vector<std::string> buttons = {"Load", "Cancel"};
    const int n = static_cast<int>(rows.size());
    int row = 0, top = 0;
    std::size_t widest = 40;
    for (std::size_t i = 0; i < rows.size(); ++i) widest = std::max(widest, rows[i].size() + marks[i].size() + 12);
    for (;;) {
        behind();
        int sh, sw;
        getmaxyx(stdscr, sh, sw);
        int visible = std::max(1, std::min(n, sh - 12));
        Box b = openBox(palette, visible + 8, static_cast<int>(std::min<std::size_t>(widest, 110)), title);
        visible = std::max(1, std::min(n, b.h - 8));
        put(b.y + 1, b.x + 3, intro, palette(Role::Dialog), b.w - 6);
        int count = static_cast<int>(std::count(ticked.begin(), ticked.end(), true));
        put(b.y + 2, b.x + 3, "Space ticks, a all, n none, Enter loads the " + std::to_string(count) + " ticked, Esc",
            palette(Role::Dialog), b.w - 6);
        if (row < n) {
            if (row < top) top = row;
            if (row >= top + visible) top = row - visible + 1;
        }
        for (int i = top; i < n && i < top + visible; ++i) {
            bool on = i == row;
            int attr = on ? palette(Role::DialogCursor) : palette(Role::Dialog);
            int y = b.y + 4 + i - top;
            put(y, b.x + 2, "", attr, b.w - 4);
            put(y, b.x + 3, std::string(ticked[static_cast<std::size_t>(i)] ? "[x] " : "[ ] ") +
                rows[static_cast<std::size_t>(i)], attr, b.w - 6 - static_cast<int>(marks[static_cast<std::size_t>(i)].size()));
            const auto& m = marks[static_cast<std::size_t>(i)];
            if (!m.empty()) put(y, b.x + b.w - 3 - static_cast<int>(m.size()), m, on ? attr : palette(Role::DialogValue));
        }
        if (top > 0) put(b.y + 3, b.x + b.w - 8, " more ", palette(Role::DialogValue));
        if (top + visible < n) put(b.y + 4 + visible, b.x + b.w - 8, " more ", palette(Role::DialogValue));
        auto xs = drawButtons(palette, b, buttons, row - n);
        refresh();

        int ch = getch();
        if (ch == KEY_MOUSE) {
            int my, mx;
            bool clicked;
            if (!mouseAt(my, mx, clicked) || !clicked) continue;
            int hit = buttonAt(b, buttons, xs, my, mx);
            if (hit == 0) return true;
            if (hit == 1) { ticked = before; return false; }
            int i = top + my - b.y - 4;
            if (my >= b.y + 4 && i >= 0 && i < n && i < top + visible && mx > b.x && mx < b.x + b.w) {
                row = i;
                ticked[static_cast<std::size_t>(i)] = !ticked[static_cast<std::size_t>(i)];
            }
        } else if (ch == KEY_UP || ch == 'k') row = (row - 1 + n + 2) % (n + 2);
        else if (ch == KEY_DOWN || ch == 'j' || ch == '\t') row = (row + 1) % (n + 2);
        else if (ch == KEY_PPAGE) row = std::max(0, row - visible);
        else if (ch == KEY_NPAGE) row = std::min(n - 1, row + visible);
        else if (ch == ' ' && row < n) { ticked[static_cast<std::size_t>(row)] = !ticked[static_cast<std::size_t>(row)]; row = std::min(n - 1, row + 1); }
        else if (ch == 'a') std::fill(ticked.begin(), ticked.end(), true);
        else if (ch == 'n') std::fill(ticked.begin(), ticked.end(), false);
        else if (isEnter(ch)) {
            if (row == n + 1) { ticked = before; return false; }
            return true;
        } else if (ch == 27) { ticked = before; return false; }
    }
}

std::optional<std::string> promptDialog(const Palette& palette, const std::string& title, const std::string& question,
                                        const std::string& initial, bool paths, const std::function<void()>& behind) {
    Modal modal;
    std::string text = initial;
    curs_set(1);
    for (;;) {
        behind();
        Box b = openBox(palette, 8, 72, title);
        put(b.y + 1, b.x + 3, question, palette(Role::Dialog), b.w - 6);
        int fieldW = b.w - 6;
        std::string shown = static_cast<int>(text.size()) >= fieldW ? text.substr(text.size() - static_cast<std::size_t>(fieldW - 1)) : text;
        put(b.y + 3, b.x + 3, shown, palette(Role::DialogCursor), fieldW);
        put(b.y + 4, b.x + 3, paths ? "Tab completes a folder.  Enter OK, Esc Cancel" : "Enter OK, Esc Cancel",
            palette(Role::Dialog), fieldW);
        move(b.y + 3, b.x + 3 + static_cast<int>(shown.size()));
        refresh();
        int ch = getch();
        if (isEnter(ch)) { curs_set(0); return text; }
        if (ch == 27) { curs_set(0); return std::nullopt; }
        if (ch == KEY_BACKSPACE || ch == 127 || ch == 8) { if (!text.empty()) text.pop_back(); }
        else if (ch == '\t' && paths) text = completePath(text);
        else if (ch == 21) text.clear();                                     // Ctrl-U
        else if (ch >= 32 && ch < 256 && ch != 127) text += static_cast<char>(ch);
    }
}

bool confirmDialog(const Palette& palette, const std::string& title, const std::string& text,
                   const std::function<void()>& behind) {
    Modal modal;
    const std::vector<std::string> buttons = {"Yes", "No"};
    int focused = 1;
    for (;;) {
        behind();
        Box b = openBox(palette, 7, std::max(40, static_cast<int>(text.size()) + 8), title);
        put(b.y + 2, b.x + 3, text, palette(Role::Dialog), b.w - 6);
        auto xs = drawButtons(palette, b, buttons, focused);
        refresh();
        int ch = getch();
        if (ch == KEY_MOUSE) {
            int my, mx;
            bool clicked;
            if (mouseAt(my, mx, clicked) && clicked) {
                int hit = buttonAt(b, buttons, xs, my, mx);
                if (hit >= 0) return hit == 0;
            }
        } else if (ch == KEY_LEFT || ch == KEY_RIGHT || ch == '\t') focused = 1 - focused;
        else if (ch == 'y' || ch == 'Y') return true;
        else if (ch == 'n' || ch == 'N' || ch == 27) return false;
        else if (isEnter(ch) || ch == ' ') return focused == 0;
    }
}

std::string completePath(const std::string& typed) {
    std::string expanded = typed;
    if (!expanded.empty() && expanded[0] == '~') {
        const char* home = std::getenv("HOME");
        expanded = std::string(home ? home : "") + expanded.substr(1);
    }
    fs::path p(expanded);
    fs::path folder = expanded.empty() || expanded.back() == '/' ? p : p.parent_path();
    std::string start = expanded.empty() || expanded.back() == '/' ? "" : p.filename().string();
    if (folder.empty()) folder = ".";
    std::vector<std::string> names;
    std::error_code ec;
    for (const auto& e : fs::directory_iterator(folder, ec))
        if (e.is_directory(ec)) {
            std::string n = e.path().filename().string();
            if (n.rfind(start, 0) == 0 && (start.rfind('.', 0) == 0 || n[0] != '.')) names.push_back(n);
        }
    if (names.empty()) return typed;
    std::string common = names[0];
    for (const auto& n : names) {
        std::size_t i = 0;
        while (i < common.size() && i < n.size() && common[i] == n[i]) ++i;
        common.resize(i);
    }
    std::string base = typed.substr(0, typed.size() - start.size());
    std::string done = base + common;
    if (names.size() == 1) done += "/";
    return done;
}

}  // namespace th::tui
