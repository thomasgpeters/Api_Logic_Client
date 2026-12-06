// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// Drawing helpers and the dialog boxes: a box with a title and a shadow, drawn over the screen, a cursor on its
// rows, OK / Cancel. Each dialog redraws the screen behind it (behind()) and waits for keys or the mouse; Esc cancels.
#pragma once

#include <functional>
#include <optional>
#include <string>
#include <vector>

#include "tui/theme.h"

namespace th::tui {

// text at y, x, cut at the screen's edge (or padded / cut to width when width >= 0)
void put(int y, int x, const std::string& text, int attr, int width = -1);
void frame(int y, int x, int h, int w, int attr);        // a box of + - |
void fill(int y, int x, int h, int w, int attr);

struct Setting {
    std::string key;
    std::string label;
    std::vector<std::string> choices;
    std::size_t chosen = 0;
};

// the Settings dialog: Up / Down move the cursor, Left / Right (or a click) change the setting under it, onChange
// shows it at once (the theme), OK keeps the choices, Cancel / Esc puts them back. True when OK.
bool settingsDialog(const Palette& palette, std::vector<Setting>& settings, const std::function<void()>& behind,
                    const std::function<void(const std::vector<Setting>&)>& onChange,
                    const std::function<void(int y, int x)>& sample);

// a list to choose one from (the category of a case); nullopt when cancelled
std::optional<std::string> pickDialog(const Palette& palette, const std::string& title, const std::string& intro,
                                      const std::vector<std::string>& options, const std::string& current,
                                      const std::function<void()>& behind);

// a list to tick (the applications to load as testing suites): Space ticks the row under the cursor, a all, n none,
// Enter or OK loads; marks[i] is shown after a row ("loaded"). False when cancelled.
bool checklistDialog(const Palette& palette, const std::string& title, const std::string& intro,
                     const std::vector<std::string>& rows, const std::vector<std::string>& marks,
                     std::vector<bool>& ticked, const std::function<void()>& behind);

// a line to type (a project's folder: Tab completes a path when paths is true); nullopt when cancelled
std::optional<std::string> promptDialog(const Palette& palette, const std::string& title, const std::string& question,
                                        const std::string& initial, bool paths, const std::function<void()>& behind);

// Yes / No
bool confirmDialog(const Palette& palette, const std::string& title, const std::string& text,
                   const std::function<void()>& behind);

std::string completePath(const std::string& typed);

}  // namespace th::tui
