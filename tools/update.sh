#!/bin/bash
# tools/update.sh - bring this Mac's copy up to date after a merge, in one step (author, 2026-11-29: "let's avoid
# that with more explicit instructions. I am in a time crunch.")
#
#     tools/update.sh
#
# Why: the FutureBasic editor keeps a project's file list in memory and writes it back into the project
# (<Project>.fbeproj/data.fbproj, Window.plist) when it saves. Pull while FB has a project open, and FB later writes its
# old list over the new one: files added since are left out of the build ("Unknown function ... PagesShow").
#
# What it does:
#   1. stops if FutureBasic is running (quit it with Command-Q first)
#   2. puts back every project's data.fbproj and Window.plist as the repository has them (FB's rewrites are dropped)
#   3. sets any other local change aside with git stash, and says so (nothing is lost: git stash list)
#   4. fetches and fast-forwards to origin/main
#   5. says what to open
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

if pgrep -i -f "FutureBasic|FBE.app" >/dev/null 2>&1; then
    echo "update: FutureBasic is running. Quit it with Command-Q (not just its window), then run tools/update.sh again."
    exit 1
fi

# 2. FB's rewrites of its project files: the repository's versions back
git ls-files -z -- '*.fbeproj/data.fbproj' '*.fbeproj/Window.plist' | xargs -0 git checkout --
echo "update: the projects' file lists are the repository's again"

# 3. anything else changed here: set aside, not lost
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    git stash push -m "tools/update.sh $(date '+%Y-%m-%d %H:%M')" >/dev/null
    echo "update: your other local changes are set aside (git stash list; git stash pop to bring them back)"
fi

# 4. up to date with main
git fetch -q origin main
if ! git merge --ff-only -q origin/main; then
    echo "update: this copy has commits main does not have, so it cannot just move forward."
    echo "        Send me the output of:  git log --oneline origin/main..HEAD"
    exit 1
fi
echo "update: up to date with main ($(git log -1 --format='%h %s' | cut -c1-80))"

# 5. the Studio's project lists its files (an empty list builds only the main program, with no error)
count=$(grep -a -c "include\|resources" "src/AppBuilder/Studio for FB.fbeproj/data.fbproj" || true)
echo "update: the Studio's project lists $count files and resources"
if [ "${count:-0}" -lt 40 ]; then
    echo "update: that is too few - the project file is damaged. Tell me; do not build."
    exit 1
fi
# ... and every one of the Studio's own source files (a list FB saved from memory drops the newest: "Unknown function")
missing=""
for f in src/AppBuilder/*.incl src/AppBuilder/*.glbl; do
    name=$(basename "$f")
    grep -a -q "\"$name\"" "src/AppBuilder/Studio for FB.fbeproj/data.fbproj" || missing="$missing\n    $name"
done
if [ -n "$missing" ]; then
    echo -e "update: the Studio's project does not list:$missing"
    echo "        FutureBasic wrote an old file list over it. Tell me; do not build."
    exit 1
fi
echo "update: every one of the Studio's source files is in its project"

# 6. what to open
echo
echo "Now open FutureBasic by double-clicking src/AppBuilder/Studio for FB.fbeproj in Finder (not from FB's recent list),"
echo "check its project window lists the files, and build. A build that compiles only _1_Studio_for_FB.m built nothing."
echo "Before the next pull: quit FutureBasic first, then run tools/update.sh again."
