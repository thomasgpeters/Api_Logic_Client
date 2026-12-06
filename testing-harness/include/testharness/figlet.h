// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// FIGlet banners: a FIGlet font (.flf) read and text laid out with the font's own fitting and smushing rules, the
// way the figlet program does it, so a banner looks the same here as on the command line.
//
// Fonts: the ones built into the harness (small, smslant, standard, slant, big: FIGlet's own, BSD licence,
// third_party/figlet) and any .flf found where figlet keeps its fonts ($FIGLET_FONTDIR, /usr/share/figlet,
// /usr/local/share/figlet, /opt/homebrew/share/figlet/fonts).
#pragma once

#include <map>
#include <optional>
#include <string>
#include <vector>

namespace th::figlet {

class Font {
public:
    static std::optional<Font> parse(const std::string& text);   // nullopt when it is not a FIGlet font

    int height() const { return height_; }
    // the text as banner lines (hard blanks shown as spaces), blank lines at the bottom removed
    std::vector<std::string> render(const std::string& text) const;
    int width(const std::string& text) const;

private:
    char smush(char left, char right, int previousWidth, int currentWidth) const;
    int smushAmount(const std::vector<std::string>& out, const std::vector<std::string>& glyph,
                    int previousWidth) const;

    int height_ = 0;
    char hardBlank_ = '$';
    int mode_ = 0;                                   // the smushing rules and fitting (FIGlet's "full layout")
    std::map<int, std::vector<std::string>> glyphs_;
};

std::vector<std::string> builtInFonts();             // small, smslant, standard, slant, big
std::vector<std::string> fontNames();                // the built-in ones, then the system's, sorted, no duplicates
std::optional<Font> load(const std::string& name);   // a built-in font, else <name>.flf in the system's folders

}  // namespace th::figlet
