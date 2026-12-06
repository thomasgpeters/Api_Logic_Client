// © 2026 Imagery Business Systems, LLC.
// SPDX-License-Identifier: MIT
//
// The layout follows figlet 2.2.5 (figlet.c: smushamt, smushem, addchar), left to right: each character is moved
// left into the line as far as its shape allows (fitting), and where the font allows it, one column further, the two
// characters meeting there merged by the font's rules (smushing).
#include "testharness/figlet.h"

#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <utility>

namespace fs = std::filesystem;

namespace th::figlet {

namespace detail {
const std::vector<std::pair<std::string, std::string>>& fontData();   // generated: figlet_fonts.cpp
}

namespace {

// FIGlet's layout bits: the six smushing rules, then fitting and smushing themselves
constexpr int kEqual = 1, kLowLine = 2, kHierarchy = 4, kPair = 8, kBigX = 16, kHardBlank = 32;
constexpr int kKern = 64, kSmush = 128;

bool in(const char* set, char c) {
    return c != '\0' && std::string(set).find(c) != std::string::npos;
}

std::vector<std::string> lines(const std::string& text) {
    std::vector<std::string> out;
    std::string line;
    std::istringstream s(text);
    while (std::getline(s, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        out.push_back(line);
    }
    return out;
}

// a character's row without its end marks (the last character, repeated, ends each row)
std::string row(std::string line) {
    while (!line.empty() && (line.back() == ' ' || line.back() == '\t')) line.pop_back();
    if (line.empty()) return line;
    char end = line.back();
    while (!line.empty() && line.back() == end) line.pop_back();
    return line;
}

std::vector<std::string> fontDirs() {
    std::vector<std::string> dirs;
    if (const char* d = std::getenv("FIGLET_FONTDIR")) dirs.push_back(d);
    for (const char* d : {"/usr/share/figlet", "/usr/share/figlet/fonts", "/usr/local/share/figlet",
                          "/usr/local/share/figlet/fonts", "/opt/homebrew/share/figlet/fonts",
                          "/opt/local/share/figlet"})
        dirs.push_back(d);
    return dirs;
}

}  // namespace

std::optional<Font> Font::parse(const std::string& text) {
    auto all = lines(text);
    if (all.empty() || all[0].rfind("flf2a", 0) != 0 || all[0].size() < 6) return std::nullopt;
    Font f;
    f.hardBlank_ = all[0][5];
    std::istringstream header(all[0].substr(6));
    int baseline = 0, maxLength = 0, oldLayout = 0, comments = 0, direction = 0, fullLayout = -1;
    header >> f.height_ >> baseline >> maxLength >> oldLayout >> comments;
    if (!header || f.height_ <= 0) return std::nullopt;
    if (!(header >> direction)) direction = 0;
    if (!(header >> fullLayout)) fullLayout = -1;
    if (fullLayout >= 0) f.mode_ = fullLayout & 255;
    else if (oldLayout == 0) f.mode_ = kKern;
    else if (oldLayout < 0) f.mode_ = 0;
    else f.mode_ = (oldLayout & 31) | kSmush;

    std::size_t at = 1 + static_cast<std::size_t>(std::max(0, comments));
    for (int code = 32; code <= 126; ++code) {
        if (at + static_cast<std::size_t>(f.height_) > all.size()) break;
        std::vector<std::string> glyph;
        for (int r = 0; r < f.height_; ++r) glyph.push_back(row(all[at++]));
        std::size_t w = 0;
        for (const auto& g : glyph) w = std::max(w, g.size());
        for (auto& g : glyph) g.resize(w, ' ');
        f.glyphs_[code] = glyph;
    }
    if (f.glyphs_.empty()) return std::nullopt;
    return f;
}

char Font::smush(char l, char r, int previousWidth, int currentWidth) const {
    if (l == ' ') return r;
    if (r == ' ') return l;
    if (previousWidth < 2 || currentWidth < 2) return '\0';
    if (!(mode_ & kSmush)) return '\0';
    if (!(mode_ & 63)) {                                 // universal smushing: the later character wins
        if (l == hardBlank_) return r;
        if (r == hardBlank_) return l;
        return r;
    }
    if ((mode_ & kHardBlank) && l == hardBlank_ && r == hardBlank_) return l;
    if (l == hardBlank_ || r == hardBlank_) return '\0';
    if ((mode_ & kEqual) && l == r) return l;
    if (mode_ & kLowLine) {
        if (l == '_' && in("|/\\[]{}()<>", r)) return r;
        if (r == '_' && in("|/\\[]{}()<>", l)) return l;
    }
    if (mode_ & kHierarchy) {
        const char* classes[] = {"|", "/\\", "[]", "{}", "()", "<>"};
        for (int i = 0; i < 6; ++i)
            for (int j = i + 1; j < 6; ++j) {
                if (in(classes[i], l) && in(classes[j], r)) return r;
                if (in(classes[i], r) && in(classes[j], l)) return l;
            }
    }
    if (mode_ & kPair) {
        std::string pair{l, r};
        if (pair == "[]" || pair == "][" || pair == "{}" || pair == "}{" || pair == "()" || pair == ")(") return '|';
    }
    if (mode_ & kBigX) {
        if (l == '/' && r == '\\') return '|';
        if (l == '\\' && r == '/') return 'Y';
        if (l == '>' && r == '<') return 'X';
    }
    return '\0';
}

int Font::smushAmount(const std::vector<std::string>& out, const std::vector<std::string>& glyph,
                      int previousWidth) const {
    if (!(mode_ & (kSmush | kKern))) return 0;
    int width = glyph.empty() ? 0 : static_cast<int>(glyph[0].size());
    int most = width;
    for (int r = 0; r < height_; ++r) {
        const std::string& line = out[static_cast<std::size_t>(r)];
        const std::string& g = glyph[static_cast<std::size_t>(r)];
        int lineEnd = static_cast<int>(line.size());              // the line's last mark (FIGlet starts on its end)
        char c1 = '\0';
        for (;; --lineEnd) {
            c1 = lineEnd < static_cast<int>(line.size()) ? line[static_cast<std::size_t>(lineEnd)] : '\0';
            if (!(lineEnd > 0 && (c1 == '\0' || c1 == ' '))) break;
        }
        int charStart = 0;
        while (charStart < static_cast<int>(g.size()) && g[static_cast<std::size_t>(charStart)] == ' ') ++charStart;
        char c2 = charStart < static_cast<int>(g.size()) ? g[static_cast<std::size_t>(charStart)] : '\0';
        int amount = charStart + static_cast<int>(line.size()) - 1 - lineEnd;
        if (c1 == '\0' || c1 == ' ') ++amount;
        else if (c2 != '\0' && smush(c1, c2, previousWidth, width) != '\0') ++amount;
        most = std::min(most, amount);
    }
    return std::max(0, most);
}

std::vector<std::string> Font::render(const std::string& text) const {
    std::vector<std::string> out(static_cast<std::size_t>(height_));
    int previousWidth = 0;
    for (unsigned char ch : text) {
        auto it = glyphs_.find(ch);
        if (it == glyphs_.end()) continue;
        const auto& glyph = it->second;
        int width = glyph.empty() ? 0 : static_cast<int>(glyph[0].size());
        int amount = smushAmount(out, glyph, previousWidth);
        for (int r = 0; r < height_; ++r) {
            std::string& line = out[static_cast<std::size_t>(r)];
            const std::string& g = glyph[static_cast<std::size_t>(r)];
            for (int k = 0; k < amount && k < static_cast<int>(g.size()); ++k) {
                int column = static_cast<int>(line.size()) - amount + k;
                if (line.empty()) continue;                                // the first character: its blank columns go
                column = std::max(0, column);
                char merged = smush(line[static_cast<std::size_t>(column)], g[static_cast<std::size_t>(k)],
                                    previousWidth, width);
                line[static_cast<std::size_t>(column)] = merged ? merged : line[static_cast<std::size_t>(column)];
            }
            line += g.substr(static_cast<std::size_t>(std::min<int>(amount, static_cast<int>(g.size()))));
        }
        previousWidth = width;
    }
    for (auto& line : out) {
        std::replace(line.begin(), line.end(), hardBlank_, ' ');
        while (!line.empty() && line.back() == ' ') line.pop_back();
    }
    while (!out.empty() && out.back().empty()) out.pop_back();
    return out;
}

int Font::width(const std::string& text) const {
    std::size_t w = 0;
    for (const auto& l : render(text)) w = std::max(w, l.size());
    return static_cast<int>(w);
}

std::vector<std::string> builtInFonts() {
    std::vector<std::string> names;
    for (const auto& [name, data] : detail::fontData()) names.push_back(name);
    return names;
}

std::vector<std::string> fontNames() {
    auto names = builtInFonts();
    std::set<std::string> seen(names.begin(), names.end()), found;
    std::error_code ec;
    for (const auto& dir : fontDirs())
        for (const auto& e : fs::directory_iterator(dir, ec))
            if (e.path().extension() == ".flf" && !seen.count(e.path().stem().string()))
                found.insert(e.path().stem().string());
    names.insert(names.end(), found.begin(), found.end());
    return names;
}

std::optional<Font> load(const std::string& name) {
    for (const auto& [n, data] : detail::fontData())
        if (n == name) return Font::parse(data);
    std::error_code ec;
    for (const auto& dir : fontDirs()) {
        fs::path p = fs::path(dir) / (name + ".flf");
        if (!fs::exists(p, ec)) continue;
        std::ifstream in(p, std::ios::binary);
        std::ostringstream s;
        s << in.rdbuf();
        if (auto f = Font::parse(s.str())) return f;      // a zipped font is not read
    }
    return std::nullopt;
}

}  // namespace th::figlet
