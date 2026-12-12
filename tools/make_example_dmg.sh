#!/bin/bash
# tools/make_example_dmg.sh - a generated app shared as a free, open-source example: one DMG with the app (built and
# signed), its FutureBasic source and its SQLite database (author, 2026-12-04: "post the source code and compiled app
# for Northwind, as well as the database file into a DMG file, share it on my fb site").
#
# Run it on the Mac, after App Builder has generated the app and FutureBasic has built it. One command, nothing to look up:
#     tools/make_example_dmg.sh                  Northwind
#     tools/make_example_dmg.sh Chinook          another project in App Builder's workspace
# It finds the project in App Builder's workspace (~/Library/Application Support/App Builder for FutureBasic/workspace),
# the built app (in the project's FBapp folder, else wherever Spotlight finds it), and the database (Project.json's
# "source"). When ../imagery-fb-site (the site's clone) is beside this repository, it also rebuilds the site there with
# the DMG on its Examples page, and says how to publish it. Each path can still be given: --help.
#     tools/make_example_dmg.sh <FBapp folder> <built .app> <database file>
#
# What it does:
#   1. the source: a copy of the FBapp folder without build products, with the database beside it, listed in the
#      project's Resources (data.fbproj), and Model.json's "database" made the file's bare name - so no path of this Mac
#      goes out, and the app finds the database in its Resources wherever it runs (src/Runtime/Data Model.incl:
#      DataDatabaseFound copies it to ~/Library/Application Support/<app>/ on the first run)
#   2. the app: a copy with the database in Contents/Resources and the same Model.json, signed again - with your
#      Developer ID when SIGN_ID is set, else ad hoc (the DMG's Read Me says how to open it: Open Anyway)
#   3. checks before anything is made: no text file names a folder of this Mac (/Users/...), no FutureBasic toolbox
#      file is in the source (they are the FB team's, not ours to give away), the database is a SQLite file
#   4. LICENSE (MIT, as the author chose on 2026-12-04: the whole source, App Builder's runtime included), NOTICE (where
#      the data comes from, what is not included), README.md (how to build it), Read Me First.txt
#   5. dist/<Name>-Example-<date>.dmg; with SIGN_ID and NOTARY_PROFILE also notarized and stapled, so it opens with no
#      question - recommended for anything posted publicly
# The Lite web app too (author, 2026-12-12: "a new DMG to the site for the downloadable Northwind lite web and lite
# desktop"): when the project has a WebApp Lite folder (Generate Web App), its built app goes in beside the desktop app
# as "<Name> Web.app", with its source ("<Name> Web Source"), and the DMG is dist/<Name>-Lite-Apps-<date>.dmg. Without
# that folder, or with WEB_APP=no, the desktop app alone, as before (<Name>-Example-<date>.dmg). WEB_DIR=<folder> names
# another web app folder.
# tools/make_site.py puts the newest of them on the site's Examples page.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fail() { echo "make_example_dmg: $*" >&2; exit 1; }
[ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ] && { sed -n '2,35p' "$0"; exit 0; }
[ "$(uname)" = "Darwin" ] || fail "run it on the Mac (it needs codesign and hdiutil)"

if [ $# -eq 3 ]; then
    source_dir="${1%/}"; app="${2%/}"; database="$3"
else
    [ $# -le 1 ] || fail "give a project name, or nothing for Northwind (--help)"
    project="${1:-Northwind}"
    workspace="$HOME/Library/Application Support/App Builder for FutureBasic/workspace"
    [ -d "$workspace" ] || fail "no App Builder workspace at $workspace"
    # the project's folder: its name, with or without " Project", any letter case
    folder=""
    for candidate in "$workspace"/*; do
        [ -d "$candidate" ] || continue
        base="$(basename "$candidate")"; lower="$(echo "$base" | tr '[:upper:]' '[:lower:]')"; want="$(echo "$project" | tr '[:upper:]' '[:lower:]')"
        if [ "$lower" = "$want" ] || [ "$lower" = "$want project" ]; then folder="$candidate"; break; fi
    done
    [ -n "$folder" ] || fail "no project \"$project\" in $workspace - its projects: $(ls "$workspace" | tr '\n' ',' | sed 's/,$//')"
    # the Lite app (an example ships with its database): "FBapp Lite" since 2026-12-11, "FBapp" before
    source_dir="$folder/FBapp Lite"
    [ -d "$source_dir" ] || source_dir="$folder/FBapp"
    [ -d "$source_dir" ] || fail "$folder has no FBapp Lite folder - Generate App (Lite) in App Builder first"
    # the database: Project.json's "source"
    [ -f "$folder/Project.json" ] || fail "no Project.json in $folder"
    database="$(plutil -extract source raw -o - "$folder/Project.json" 2>/dev/null || true)"
    [ -n "$database" ] || fail "Project.json in $folder names no database (\"source\")"
    [ -f "$database" ] || fail "the project's database is not at $database (moved?)"
    # the built app: every build of it this Mac has (in FBapp, where FutureBasic builds it, and wherever Spotlight finds
    # one), and of those the newest whose Model.json is the generated one - a build of this very generation
    candidates=()
    while IFS= read -r -d '' c; do candidates+=("$c"); done < <(find "$source_dir" -maxdepth 3 -name "*.app" -type d -print0 2>/dev/null)
    while IFS= read -r c; do candidates+=("$c"); done < <(mdfind "kMDItemFSName == '$project*.app'c" 2>/dev/null || true)
    app=""
    for c in "${candidates[@]}"; do
        [ -f "$c/Contents/Resources/Model.json" ] || continue
        cmp -s "$c/Contents/Resources/Model.json" "$source_dir/Model.json" || continue
        if [ -z "$app" ] || [ "$c" -nt "$app" ]; then app="$c"; fi
    done
    if [ -z "$app" ]; then
        echo "make_example_dmg: no build of the source as last generated ($(stat -f '%Sm' "$source_dir/Model.json")). The builds found:" >&2
        for c in "${candidates[@]}"; do
            [ -d "$c/Contents/MacOS" ] && echo "  $(stat -f '%Sm' "$(ls -t "$c/Contents/MacOS/"* | head -1)")  $c" >&2
        done
        fail "open $source_dir/$(cd "$source_dir" && ls -d *.fbeproj | head -1) in FutureBasic, build it (Command-B), then run this again"
    fi
    [ -n "$app" ] || fail "no built $project app found - open $source_dir in FutureBasic and build it (Command-B), then run this again"
    echo "make_example_dmg: project  $folder"
    echo "make_example_dmg: app      $app"
    echo "make_example_dmg: database $database"
fi

[ -d "$source_dir" ] || fail "no folder $source_dir"
ls "$source_dir"/*.fbeproj >/dev/null 2>&1 || fail "$source_dir has no .fbeproj: give the generated app's FBapp folder"
[ -f "$source_dir/Model.json" ] || fail "$source_dir has no Model.json: give the generated app's FBapp folder"
[ -d "$app" ] && [ -f "$app/Contents/Resources/Model.json" ] || fail "no generated app at $app - build it in FutureBasic first"
[ -f "$database" ] || fail "no database at $database"
[ "$(head -c 15 "$database")" = "SQLite format 3" ] || fail "$database is not a SQLite database"

# the Lite web app (Generate Web App): its folder, and its build as last generated
web_dir="${WEB_DIR:-}"
if [ -z "$web_dir" ] && [ -n "${folder:-}" ] && [ -d "$folder/WebApp Lite" ]; then web_dir="$folder/WebApp Lite"; fi
[ "${WEB_APP:-}" = "no" ] && web_dir=""
web_app=""
if [ -n "$web_dir" ]; then
    web_dir="${web_dir%/}"
    [ -f "$web_dir/Model.json" ] && [ -f "$web_dir/Web Pages.json" ] || fail "$web_dir is not a generated web app (no Model.json / Web Pages.json)"
    while IFS= read -r -d '' c; do
        [ -f "$c/Contents/Resources/Web Pages.json" ] || continue
        cmp -s "$c/Contents/Resources/Web Pages.json" "$web_dir/Web Pages.json" || continue
        cmp -s "$c/Contents/Resources/Model.json" "$web_dir/Model.json" || continue
        if [ -z "$web_app" ] || [ "$c" -nt "$web_app" ]; then web_app="$c"; fi
    done < <(find "$web_dir" -maxdepth 3 -name "*.app" -type d -not -path "*.app/*" -print0 2>/dev/null)
    [ -n "$web_app" ] || fail "the web app in $web_dir is not built as last generated: open $(cd "$web_dir" && ls -d *.fbeproj | head -1)
in FutureBasic, build it (Command-B), then run this again (or WEB_APP=no to leave the web app out)"
    web_built="$(ls -t "$web_app/Contents/MacOS/"* 2>/dev/null | head -1)"; [ -n "$web_built" ] || fail "$web_app has no program in Contents/MacOS - build it again"
    newest="$(find "$web_dir" -path "*.app" -prune -o -type f \( -name "*.incl" -o -name "*.main" -o -name "*.glbl" \) -newer "$web_built" -print 2>/dev/null | head -1)"
    [ -z "$newest" ] || fail "the web app was built before $(basename "$newest") was last changed. Build it again in FutureBasic, and run this again."
    echo "make_example_dmg: web app  $web_app"
fi

# the generated source must carry this repository's runtime (Generate App copies it in), and the app must be built from
# that source: otherwise the DMG ships an older app than the one this script prepares for (the database inside it)
stale=""
for f in "$source_dir"/*.incl "$source_dir"/*.glbl ${web_dir:+"$web_dir"/*.incl "$web_dir"/*.glbl}; do
    base="$(basename "$f")"
    [ -f "$root/src/Runtime/$base" ] || continue
    cmp -s "$f" "$root/src/Runtime/$base" || stale="$stale $base,"
done
[ -z "$stale" ] || fail "the generated source has an older runtime than this repository (${stale%,} ). In App Builder, open
the project and Generate App; then build the app in FutureBasic, and run this again."
built="$(ls -t "$app/Contents/MacOS/"* 2>/dev/null | head -1)"; [ -n "$built" ] || fail "$app has no program in Contents/MacOS - build it again in FutureBasic"
cmp -s "$app/Contents/Resources/Model.json" "$source_dir/Model.json" || fail "the app's Model.json is not the generated one: it was
built from an earlier generation. Build it again in FutureBasic, and run this again."
newest="$(find "$source_dir" -path "*.app" -prune -o -type f \( -name "*.incl" -o -name "*.main" -o -name "*.glbl" \) -newer "$built" -print 2>/dev/null | head -1)"
[ -z "$newest" ] || fail "the app ($(stat -f '%Sm' "$built")) was built before $(basename "$newest") was last changed ($(stat -f '%Sm' "$newest")).
Build it again in FutureBasic, and run this again."

name="$(basename "$app" .app)"
dbname="$(basename "$database")"
day="$(date +%Y-%m-%d)"
year="$(date +%Y)"
out="$root/dist"
dmg="$out/$name-Example-$day.dmg"
volume="$name Example"
web_name="$name Web"
if [ -n "$web_app" ]; then dmg="$out/$name-Lite-Apps-$day.dmg"; volume="$name Lite Apps"; fi

stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
src="$stage/$name Source"

echo "make_example_dmg: the source"
mkdir -p "$src"
rsync -a --exclude '.DS_Store' --exclude '*.app' --exclude 'build' --exclude 'Build' --exclude '.git' "$source_dir/" "$src/"
cp "$database" "$src/$dbname"

# Model.json: the database by its file name only
point_model() { sed -E -i '' 's#("database"[[:space:]]*:[[:space:]]*")[^"]*"#\1'"$dbname"'"#' "$1"; grep -q "\"$dbname\"" "$1" || fail "could not set the database in $1"; }
point_model "$src/Model.json"

# the project's Resources: the database beside Model.json (data.fbproj keeps FB's line endings, CR or LF)
proj="$(ls -d "$src"/*.fbeproj | head -1)"
if ! grep -q "resources \"$dbname\"" "$proj/data.fbproj"; then
    perl -0777 -pi -e 's/(resources "Model\.json")(\r\n|\r|\n)/$1$2resources "'"$dbname"'"$2/' "$proj/data.fbproj"
    grep -q "resources \"$dbname\"" "$proj/data.fbproj" || fail "could not add $dbname to $proj/data.fbproj"
fi

echo "make_example_dmg: the app"
ditto "$app" "$stage/$name.app"
cp "$database" "$stage/$name.app/Contents/Resources/$dbname"
point_model "$stage/$name.app/Contents/Resources/Model.json"

# the web app: the same database and Model.json, under its own name; its source as the desktop's
same_data=""
web_bundle="$web_name"
if [ -n "$web_app" ]; then
    echo "make_example_dmg: the web app"
    ditto "$web_app" "$stage/$web_name.app"
    cp "$database" "$stage/$web_name.app/Contents/Resources/$dbname"
    point_model "$stage/$web_name.app/Contents/Resources/Model.json"
    web_src="$stage/$web_name Source"
    mkdir -p "$web_src"
    rsync -a --exclude '.DS_Store' --exclude '*.app' --exclude 'build' --exclude 'Build' --exclude 'build_temp_*' --exclude '.git' \
        --exclude '.app.started' --exclude '.als.pid' --exclude 'nginx.pid' --exclude '*.log' "$web_dir/" "$web_src/"
    cp "$database" "$web_src/$dbname"
    point_model "$web_src/Model.json"
    web_proj="$(ls -d "$web_src"/*.fbeproj | head -1)"
    if ! grep -q "resources \"$dbname\"" "$web_proj/data.fbproj"; then
        perl -0777 -pi -e 's/(resources "Model\.json")(\r\n|\r|\n)/$1$2resources "'"$dbname"'"$2/' "$web_proj/data.fbproj"
        grep -q "resources \"$dbname\"" "$web_proj/data.fbproj" || fail "could not add $dbname to $web_proj/data.fbproj"
    fi
    # the data's folder is the app's CFBundleName (Data Model.incl DataDatabaseFound): the same name, the same data
    desktop_bundle="$(plutil -extract CFBundleName raw -o - "$stage/$name.app/Contents/Info.plist" 2>/dev/null || echo "$name")"
    web_bundle="$(plutil -extract CFBundleName raw -o - "$stage/$web_name.app/Contents/Info.plist" 2>/dev/null || echo "$web_name")"
    [ "$desktop_bundle" = "$web_bundle" ] && same_data="yes"
fi
find "$stage" -name ".DS_Store" -delete

echo "make_example_dmg: checks"
# no folder of this Mac in a text file (the compiled program may carry build paths: reported, not refused)
leaks="$(grep -rIlE '/Users/|\\/Users\\/' "$stage" --exclude-dir="$name.app" --exclude-dir="$web_name.app" | sed "s|^$stage/||" || true)"   # JSON writes / as \/
[ -z "$leaks" ] || fail "these files name a folder on this Mac - take the path out and run again:
$leaks"
for a in "$stage/$name.app" ${web_app:+"$stage/$web_name.app"}; do
    grep -rIlE '/Users/|\\/Users\\/' "$a/Contents/Resources" >/dev/null 2>&1 && fail "a file in $(basename "$a")'s Resources names a folder on this Mac"
done
if strings "$stage/$name.app/Contents/MacOS/"* 2>/dev/null | grep -q "/Users/"; then
    echo "make_example_dmg: note - the compiled program contains a /Users/ path (FutureBasic's build path); harmless, but it shows your user name"
fi
# no FutureBasic toolbox file in the source
fb_headers="$(ls -d /Applications/FutureBasic*.app/Contents/Resources/Headers 2>/dev/null | head -1 || true)"
if [ -n "$fb_headers" ]; then
    while IFS= read -r -d '' f; do
        base="$(basename "$f")"
        if find "$fb_headers" -name "$base" -print -quit | grep -q .; then
            fail "$base is a FutureBasic toolbox file - it is the FB team's and stays out of the source"
        fi
    done < <(find "$src" ${web_app:+"$stage/$web_name Source"} -name "*.incl" -print0)
fi

for a in "$stage/$name.app" ${web_app:+"$stage/$web_name.app"}; do
    if [ -n "${SIGN_ID:-}" ]; then
        echo "make_example_dmg: signing $(basename "$a") with $SIGN_ID"
        codesign --force --deep --options runtime --timestamp --sign "$SIGN_ID" "$a"
    else
        echo "make_example_dmg: signing $(basename "$a") ad hoc (no SIGN_ID: macOS asks once, the first time it is opened)"
        codesign --force --deep --sign - "$a"
    fi
    codesign --verify --deep --strict "$a"
done

cat > "$stage/LICENSE.txt" <<EOF
MIT License

Copyright (c) $year Imagery Business Systems, LLC

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
EOF
cp "$stage/LICENSE.txt" "$src/LICENSE"
[ -z "$web_app" ] || cp "$stage/LICENSE.txt" "$stage/$web_name Source/LICENSE"

cat > "$stage/NOTICE.txt" <<EOF
$name - an example app made with App Builder for FutureBasic

The source (the "$name Source" folder) and the app are under the MIT License (LICENSE.txt): the app's own files and
the runtime App Builder copies into every app it makes, LogicBank for FutureBasic and the SQL Generator among them.

The data ($dbname) is the Northwind sample database, first published by Microsoft as a sample for its database
products, in the SQLite version that API Logic Server uses for its own examples. It is sample data: the companies,
people and orders in it are made up.

Not included: FutureBasic and its toolbox headers. They belong to the FutureBasic team; to build the source you need
FutureBasic on your Mac (free, from brilorsoftware.com).
EOF
cp "$stage/NOTICE.txt" "$src/NOTICE"
[ -z "$web_app" ] || cp "$stage/NOTICE.txt" "$stage/$web_name Source/NOTICE"

cat > "$src/README.md" <<EOF
# $name - source

A Mac app for the Northwind database, generated by App Builder for FutureBasic and built with FutureBasic. MIT
License (\`LICENSE\`); where the data comes from: \`NOTICE\`.

## Build it

1. Copy this folder somewhere you keep projects (for example your Desktop).
2. Open \`$(basename "$proj")\` in FutureBasic (7.1 or later).
3. Build and run. The build settings already link SQLite (\`-lsqlite3\`); \`$dbname\` is in the project's Resources.

The first time it runs, the app copies \`$dbname\` to \`~/Library/Application Support/$name/\` and works on that
copy from then on, so your changes are kept and the app itself is never written to. To start again from the
original data, quit the app and delete that folder.

## Where things are

\`README.md\` files are App Builder's tour of a generated project; the short version:
- \`$name.main\`, \`Windows.incl\`, \`Menus.incl\`, \`EventHandlers.incl\` - the app.
- \`<Entity> Binding.incl\` and the \`<Entity>Form.xib\` / \`<Entity>List.xib\` pairs - one screen per table.
- \`Rules.incl\` - the business rules (LogicBank for FutureBasic).
- The data runtime (\`Data SQLite.incl\`, \`DataObject*.incl\`, \`Data Model.incl\`, \`Data Records.incl\`) and the app
  shell (\`App Shell.incl\` and its helpers) - the same in every app App Builder makes.

Copyright (c) $year Imagery Business Systems, LLC.
EOF

cat > "$stage/Read Me First.txt" <<EOF
$name - a free example app made with App Builder for FutureBasic ($day)

The app:
1. Drag "$name.app" onto Applications, and open it.
2. If macOS says it cannot check the app for malicious software: open System Settings, Privacy & Security, scroll
   to the message about "$name", and click Open Anyway. macOS asks once.
3. The first time it runs it copies the Northwind data to ~/Library/Application Support/$name/; your changes stay
   there. To start again from the original data, quit the app and delete that folder.

The source ("$name Source"): open the .fbeproj in FutureBasic to build it yourself; its README.md says more.
EOF
if [ -n "$web_app" ]; then
    if [ -n "$same_data" ]; then
        data_line="It works on the same copy of the data as $name.app: a change made in one shows in the other."
    else
        data_line="It keeps its own copy of the data, in ~/Library/Application Support/$web_bundle/."
    fi
    cat >> "$stage/Read Me First.txt" <<EOF

The web app ("$web_name.app"): the same Northwind data in your browser, served by the app itself.
1. Drag "$web_name.app" onto Applications, and open it (Open Anyway, as above, the first time).
2. It runs in the background, with no window: its icon in the menu bar has Open, which shows it in your browser
   (or go to http://127.0.0.1:8090/ yourself). Quit, in the same menu, stops it.
3. $data_line
4. Only this Mac can reach it (127.0.0.1); running it on a server is in its source's README.md.

The web app's source ("$web_name Source"): open the .fbeproj in FutureBasic to build it; Start.command there starts
the build and opens the browser.
EOF
    cat >> "$stage/$web_name Source/README.md" <<EOF

---
In this DMG: the web app's source as App Builder generated it, with $dbname beside it and in the project's Resources
(Model.json names it by its file name). Copyright (c) $year Imagery Business Systems, LLC. MIT License (LICENSE).
EOF
fi
cat >> "$stage/Read Me First.txt" <<EOF

MIT License (LICENSE.txt). Where the data comes from: NOTICE.txt.
Made by Imagery Business Systems, LLC - https://fb.imagery-business-systems.com/
EOF
ln -s /Applications "$stage/Applications"

mkdir -p "$out"
rm -f "$dmg"
echo "make_example_dmg: making $(basename "$dmg")"
hdiutil create -volname "$volume" -srcfolder "$stage" -ov -format UDZO "$dmg" >/dev/null

if [ -n "${SIGN_ID:-}" ] && [ -n "${NOTARY_PROFILE:-}" ]; then
    echo "make_example_dmg: notarizing (a few minutes)"
    codesign --force --sign "$SIGN_ID" --timestamp "$dmg"
    xcrun notarytool submit "$dmg" --keychain-profile "$NOTARY_PROFILE" --wait
    xcrun stapler staple "$dmg"
fi

site="$(cd "$root/.." && pwd)/imagery-fb-site"
if [ -f "$dmg" ] && [ -d "$site/.git" ] && command -v python3 >/dev/null; then
    echo "make_example_dmg: the site, with the DMG on its Examples page ($site)"
    python3 "$root/tools/make_site.py" "$site" >/dev/null
    echo "  to publish it:  cd \"$site\" && git add -A && git commit -m \"$name example app\" && git push"
    echo "  then merge on GitHub; the page: https://thomasgpeters.github.io/imagery-fb-site/examples/$(echo "$name" | tr '[:upper:]' '[:lower:]')/"
fi

echo "make_example_dmg: done"
echo "  $dmg"
echo "  $(du -h "$dmg" | cut -f1), sha256 $(shasum -a 256 "$dmg" | cut -d' ' -f1)"
