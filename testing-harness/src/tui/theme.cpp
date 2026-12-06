// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
#include "tui/theme.h"

#include <curses.h>

#include <map>

namespace th::tui {

namespace {

struct Style {
    short fg, bg;
    int extra;      // A_BOLD, A_DIM, ...
};

constexpr short D = -1;     // the terminal's own colour

using Table = std::map<Role, Style>;

// the badges and the dialog's shadow: the same in every coloured theme (author, 2026-12-06: "pass fail is green and
// red. Not tested is black with white lettering untested")
void common(Table& t) {
    t[Role::BadgePass] = {COLOR_WHITE, COLOR_GREEN, A_BOLD};
    t[Role::BadgeFail] = {COLOR_WHITE, COLOR_RED, A_BOLD};
    t[Role::BadgeUntested] = {COLOR_WHITE, COLOR_BLACK, 0};
    t[Role::BadgeRunning] = {COLOR_BLACK, COLOR_YELLOW, A_BOLD};
    t[Role::Shadow] = {COLOR_BLACK, COLOR_BLACK, 0};
}

void banner(Table& t, short colour, short bg) {
    for (Role r : {Role::Banner1, Role::Banner2, Role::Banner3, Role::Banner4, Role::Banner5, Role::Banner6})
        t[r] = {colour, bg, A_BOLD};
}

Table dark() {
    Table t = {
        {Role::Text, {COLOR_WHITE, COLOR_BLACK, 0}}, {Role::Dim, {COLOR_WHITE, COLOR_BLACK, A_DIM}},
        {Role::Title, {COLOR_CYAN, COLOR_BLACK, A_BOLD}}, {Role::Border, {COLOR_BLUE, COLOR_BLACK, 0}},
        {Role::FocusBorder, {COLOR_CYAN, COLOR_BLACK, A_BOLD}}, {Role::Cursor, {COLOR_BLACK, COLOR_CYAN, 0}},
        {Role::CursorDim, {COLOR_WHITE, COLOR_BLUE, 0}}, {Role::Checked, {COLOR_YELLOW, COLOR_BLACK, A_BOLD}},
        {Role::Pass, {COLOR_GREEN, COLOR_BLACK, A_BOLD}}, {Role::Fail, {COLOR_RED, COLOR_BLACK, A_BOLD}},
        {Role::Running, {COLOR_YELLOW, COLOR_BLACK, A_BOLD}}, {Role::Pending, {COLOR_WHITE, COLOR_BLACK, A_DIM}},
        {Role::Button, {COLOR_WHITE, COLOR_BLUE, 0}}, {Role::ButtonFocus, {COLOR_BLACK, COLOR_CYAN, A_BOLD}},
        {Role::ButtonOff, {COLOR_BLACK, COLOR_BLACK, A_BOLD}}, {Role::Status, {COLOR_BLACK, COLOR_WHITE, 0}},
        {Role::StatusProblem, {COLOR_WHITE, COLOR_RED, A_BOLD}}, {Role::Tab, {COLOR_CYAN, COLOR_BLACK, 0}},
        {Role::TabOn, {COLOR_BLACK, COLOR_CYAN, A_BOLD}}, {Role::Dialog, {COLOR_WHITE, COLOR_BLUE, 0}},
        {Role::DialogTitle, {COLOR_YELLOW, COLOR_BLUE, A_BOLD}}, {Role::DialogCursor, {COLOR_BLACK, COLOR_CYAN, A_BOLD}},
        {Role::DialogValue, {COLOR_CYAN, COLOR_BLUE, A_BOLD}},
        {Role::Progress, {COLOR_GREEN, COLOR_BLACK, A_BOLD}}, {Role::ProgressEmpty, {COLOR_BLUE, COLOR_BLACK, 0}},
    };
    banner(t, COLOR_CYAN, COLOR_BLACK);
    common(t);
    return t;
}

Table light() {
    Table t = {
        {Role::Text, {COLOR_BLACK, COLOR_WHITE, 0}}, {Role::Dim, {COLOR_BLACK, COLOR_WHITE, A_DIM}},
        {Role::Title, {COLOR_BLUE, COLOR_WHITE, A_BOLD}}, {Role::Border, {COLOR_BLACK, COLOR_WHITE, A_DIM}},
        {Role::FocusBorder, {COLOR_BLUE, COLOR_WHITE, A_BOLD}}, {Role::Cursor, {COLOR_WHITE, COLOR_BLUE, 0}},
        {Role::CursorDim, {COLOR_BLACK, COLOR_CYAN, 0}}, {Role::Checked, {COLOR_MAGENTA, COLOR_WHITE, A_BOLD}},
        {Role::Pass, {COLOR_GREEN, COLOR_WHITE, A_BOLD}}, {Role::Fail, {COLOR_RED, COLOR_WHITE, A_BOLD}},
        {Role::Running, {COLOR_BLUE, COLOR_WHITE, A_BOLD}}, {Role::Pending, {COLOR_BLACK, COLOR_WHITE, A_DIM}},
        {Role::Button, {COLOR_BLACK, COLOR_CYAN, 0}}, {Role::ButtonFocus, {COLOR_WHITE, COLOR_BLUE, A_BOLD}},
        {Role::ButtonOff, {COLOR_WHITE, COLOR_WHITE, A_DIM}}, {Role::Status, {COLOR_WHITE, COLOR_BLACK, 0}},
        {Role::StatusProblem, {COLOR_WHITE, COLOR_RED, A_BOLD}}, {Role::Tab, {COLOR_BLUE, COLOR_WHITE, 0}},
        {Role::TabOn, {COLOR_WHITE, COLOR_BLUE, A_BOLD}}, {Role::Dialog, {COLOR_BLACK, COLOR_CYAN, 0}},
        {Role::DialogTitle, {COLOR_BLUE, COLOR_CYAN, A_BOLD}}, {Role::DialogCursor, {COLOR_WHITE, COLOR_BLUE, A_BOLD}},
        {Role::DialogValue, {COLOR_BLUE, COLOR_CYAN, A_BOLD}},
        {Role::Progress, {COLOR_GREEN, COLOR_WHITE, A_BOLD}}, {Role::ProgressEmpty, {COLOR_BLACK, COLOR_WHITE, A_DIM}},
    };
    banner(t, COLOR_BLUE, COLOR_WHITE);
    common(t);
    return t;
}

Table colorful() {
    Table t = {
        {Role::Text, {D, D, 0}}, {Role::Dim, {D, D, A_DIM}}, {Role::Title, {COLOR_MAGENTA, D, A_BOLD}},
        {Role::Border, {COLOR_CYAN, D, 0}}, {Role::FocusBorder, {COLOR_YELLOW, D, A_BOLD}},
        {Role::Cursor, {COLOR_BLACK, COLOR_YELLOW, 0}}, {Role::CursorDim, {COLOR_BLACK, COLOR_CYAN, 0}},
        {Role::Checked, {COLOR_MAGENTA, D, A_BOLD}}, {Role::Pass, {COLOR_GREEN, D, A_BOLD}},
        {Role::Fail, {COLOR_RED, D, A_BOLD}}, {Role::Running, {COLOR_YELLOW, D, A_BOLD}},
        {Role::Pending, {COLOR_BLUE, D, 0}}, {Role::Button, {COLOR_WHITE, COLOR_MAGENTA, A_BOLD}},
        {Role::ButtonFocus, {COLOR_BLACK, COLOR_YELLOW, A_BOLD}}, {Role::ButtonOff, {COLOR_BLACK, D, A_BOLD}},
        {Role::Status, {COLOR_BLACK, COLOR_CYAN, 0}}, {Role::StatusProblem, {COLOR_WHITE, COLOR_RED, A_BOLD}},
        {Role::Tab, {COLOR_MAGENTA, D, 0}}, {Role::TabOn, {COLOR_BLACK, COLOR_MAGENTA, A_BOLD}},
        {Role::Dialog, {COLOR_WHITE, COLOR_MAGENTA, 0}}, {Role::DialogTitle, {COLOR_YELLOW, COLOR_MAGENTA, A_BOLD}},
        {Role::DialogCursor, {COLOR_BLACK, COLOR_YELLOW, A_BOLD}}, {Role::DialogValue, {COLOR_CYAN, COLOR_MAGENTA, A_BOLD}},
        {Role::Progress, {COLOR_GREEN, D, A_BOLD}}, {Role::ProgressEmpty, {COLOR_MAGENTA, D, 0}},
        // the banner as a rainbow, a colour a row
        {Role::Banner1, {COLOR_RED, D, A_BOLD}}, {Role::Banner2, {COLOR_YELLOW, D, A_BOLD}},
        {Role::Banner3, {COLOR_GREEN, D, A_BOLD}}, {Role::Banner4, {COLOR_CYAN, D, A_BOLD}},
        {Role::Banner5, {COLOR_BLUE, D, A_BOLD}}, {Role::Banner6, {COLOR_MAGENTA, D, A_BOLD}},
    };
    common(t);
    return t;
}

// the base theme: attributes only
int baseAttr(Role r) {
    switch (r) {
        case Role::Dim: case Role::Pending: case Role::BadgeUntested: case Role::ButtonOff: case Role::Shadow:
        case Role::ProgressEmpty:
            return A_DIM;
        case Role::Title: case Role::FocusBorder: case Role::Checked: case Role::Pass: case Role::Running:
        case Role::BadgeRunning: case Role::DialogCursor: case Role::Progress: case Role::Banner1:
        case Role::Banner2: case Role::Banner3: case Role::Banner4: case Role::Banner5: case Role::Banner6:
            return A_BOLD;
        case Role::Cursor: case Role::Button: case Role::Status: case Role::Dialog: case Role::TabOn:
            return A_REVERSE;
        case Role::CursorDim: case Role::Tab:
            return A_UNDERLINE;
        case Role::Fail: case Role::BadgePass: case Role::ButtonFocus: case Role::StatusProblem:
        case Role::DialogTitle: case Role::DialogValue:
            return A_BOLD | A_REVERSE;
        case Role::BadgeFail:
            return A_BOLD | A_REVERSE | A_UNDERLINE;
        default:
            return 0;
    }
}

}  // namespace

const std::vector<std::string>& themeNames() {
    static const std::vector<std::string> names = {"dark", "light", "colorful", "base"};
    return names;
}

Palette::Palette(const std::string& name) { apply(name); }

void Palette::apply(const std::string& name) {
    name_ = name;
    Table table;
    if (name == "dark") table = dark();
    else if (name == "light") table = light();
    else if (name == "colorful") table = colorful();
    else if (name != "base") { name_ = "dark"; table = dark(); }
    bool colours = has_colors() && name_ != "base";
    if (colours) use_default_colors();
    for (int i = 0; i < static_cast<int>(Role::Count); ++i) {
        Role r = static_cast<Role>(i);
        auto it = table.find(r);
        if (colours && it != table.end() && i + 1 < COLOR_PAIRS) {
            init_pair(static_cast<short>(i + 1), it->second.fg, it->second.bg);
            attrs_[i] = COLOR_PAIR(i + 1) | it->second.extra;
        } else {
            attrs_[i] = baseAttr(r);
        }
    }
}

}  // namespace th::tui
