#!/bin/bash
# Copyright (c) 2026 Imagery Business Systems, LLC.
# SPDX-License-Identifier: MIT
# ==============================================================================
# publish_site.sh - put new content on Imagery's FutureBasic site, in one step (on the Mac)
# ==============================================================================
# Builds the site from this repository (tools/make_site.py: the pages, the downloads, the newest DMGs in dist/),
# checks it (tools/check_site.py), shows what changed, and after you say yes commits it to the site's main branch and
# pushes: GitHub Pages publishes it a minute or two later.
#
# Usage, from the Api_Logic_Client folder:
#   tools/publish_site.sh                      # the site checkout beside this one (../imagery-fb-site)
#   tools/publish_site.sh ~/path/to/imagery-fb-site
#   tools/publish_site.sh --yes                # no question before the push
#
# It stops, changing nothing, when the site checkout has changes of its own, or when its main has commits that are not
# on GitHub (so a push never surprises you). FutureBasic's build output never goes into a download (make_site.py).
# ==============================================================================

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SITE="${HERE}/../imagery-fb-site"
ASK=1
for arg in "$@"; do
    case "$arg" in
        --yes)     ASK=0 ;;
        -h|--help) sed -n '5,19p' "$0"; exit 0 ;;
        *)         SITE="$arg" ;;
    esac
done
SITE="$(cd "$SITE" 2>/dev/null && pwd)" || { echo "No site checkout at $SITE (clone imagery-fb-site beside this folder, or name it)." >&2; exit 1; }
[ -d "$SITE/.git" ] || { echo "$SITE is not a git checkout." >&2; exit 1; }

echo "==> The site checkout: $SITE"
if [ -n "$(git -C "$SITE" status --porcelain)" ]; then
    echo "It has changes of its own (git status below). Commit or set them aside (git -C \"$SITE\" stash -u), then run this again." >&2
    git -C "$SITE" status --short >&2
    exit 1
fi
git -C "$SITE" fetch -q origin main
git -C "$SITE" checkout -q main
if [ -n "$(git -C "$SITE" log --oneline origin/main..main)" ]; then
    echo "The site's main has commits that are not on GitHub:" >&2
    git -C "$SITE" log --oneline origin/main..main >&2
    echo "Push or remove them first." >&2
    exit 1
fi
git -C "$SITE" merge -q --ff-only origin/main

echo "==> Building the site from $(git -C "$HERE" log -1 --format='%h %s' | cut -c1-80)"
python3 "$HERE/tools/make_site.py" "$SITE"

echo "==> Checking it"
if ! checks=$(python3 "$HERE/tools/check_site.py" "$SITE"); then
    echo "$checks" | grep -E "^FAIL|failed" >&2
    echo "The site's checks failed: nothing was published (the build is left in $SITE to look at)." >&2
    exit 1
fi
echo "$checks" | tail -1

if [ -z "$(git -C "$SITE" status --porcelain)" ]; then
    echo "==> Nothing new: the site is already up to date."
    exit 0
fi

echo "==> What changes on the site:"
git -C "$SITE" status --short
lite=$(grep -o 'downloads/App-Builder-for-FutureBasic-Lite[^"]*\.dmg' "$SITE/app-builder/lite.html" | head -1 || true)
[ -n "$lite" ] && echo "    The Lite button downloads: ${lite#downloads/}"

if [ "$ASK" -eq 1 ]; then
    read -r -p "Publish these changes to the site now? [y/N] " answer
    case "$answer" in
        y|Y|yes|YES) ;;
        *) echo "Not published. To undo the build: git -C \"$SITE\" checkout -- . && git -C \"$SITE\" clean -fd"; exit 1 ;;
    esac
fi

git -C "$SITE" add -A
git -C "$SITE" commit -q -m "Site update $(date +%Y-%m-%d), from Api_Logic_Client $(git -C "$HERE" log -1 --format=%h)"
git -C "$SITE" push -q origin main
echo "==> Published ($(git -C "$SITE" log -1 --format=%h)). The site shows it in a minute or two:"
echo "    https://thomasgpeters.github.io/imagery-fb-site/"
