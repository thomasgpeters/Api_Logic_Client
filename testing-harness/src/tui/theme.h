// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The screen's colours by role: drawing code names a role, never a colour. Themes: dark, light, colorful, base
// (base: no colours, only bold / reverse / dim, for any terminal). Chosen in the Settings dialog.
// The status badges are the same in every coloured theme: PASS white on green, FAIL white on red, untested white on
// black, running black on yellow.
#pragma once

#include <string>
#include <vector>

namespace th::tui {

enum class Role {
    Text, Dim, Title, Border, FocusBorder, Cursor, CursorDim, Checked,
    Pass, Fail, Running, Pending,
    BadgePass, BadgeFail, BadgeUntested, BadgeRunning,
    Button, ButtonFocus, ButtonOff, Status, StatusProblem,
    Tab, TabOn,
    Dialog, DialogTitle, DialogCursor, DialogValue, Shadow,
    Banner1, Banner2, Banner3, Banner4, Banner5, Banner6,     // the FIGlet banner's rows (one colour, or a rainbow)
    Progress, ProgressEmpty,                                  // the run's progress bar
    Count
};

const std::vector<std::string>& themeNames();

class Palette {
public:
    explicit Palette(const std::string& name);
    void apply(const std::string& name);       // curses must be started
    const std::string& name() const { return name_; }
    int operator()(Role r) const { return attrs_[static_cast<int>(r)]; }

private:
    std::string name_;
    int attrs_[static_cast<int>(Role::Count)] = {};
};

}  // namespace th::tui
