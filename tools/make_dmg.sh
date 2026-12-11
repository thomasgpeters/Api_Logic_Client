#!/bin/bash
# tools/make_dmg.sh - App Builder for FutureBasic, the DMG people download (author, 2026-11-28: "we should still be
# able to ship a package installer (DMG) for the AppBuilder").
#
# Run it on the Mac, after building Studio for FB in FutureBasic (FB builds "Studio for FB.app" beside the project):
#     tools/make_dmg.sh                      the app from src/AppBuilder, the DMG into dist/
#     tools/make_dmg.sh "/path/to/Studio for FB.app"
#     tools/make_dmg.sh --test               a test DMG, allowed with the TEST licence key (never to publish)
#
# What it does:
#   1. copies the app, and puts the runtime and templates inside it (Contents/Resources/Library/Runtime, /Templates):
#      a downloaded Studio has no repository, and copies them from there (Studio Library.incl)
#   2. signs it: with your Developer ID when SIGN_ID is set ("Developer ID Application: Imagery Business Systems,
#      LLC (TEAMID)"), else ad hoc (an Apple silicon Mac needs at least that). Without a Developer ID, macOS asks
#      once, the first time it is opened: the DMG's "Read Me First.txt" says how (Open Anyway)
#   3. makes dist/App-Builder-for-FutureBasic-Lite-<version>-<date>.dmg (the version: VERSION, also stamped in the app): the app, a link to Applications, the Read Me
#   4. with SIGN_ID and NOTARY_PROFILE (a notarytool keychain profile) also notarizes and staples it, so it opens
#      with no question at all
#   5. when the site's clone (../imagery-fb-site) is beside this repository, rebuilds it with the Lite button on this DMG
# It refuses to make a release while the Studio carries the TEST licence key (src/AppBuilder/Licence.incl): that key's
# private half is in this repository, so anyone could sign a licence the app would accept - a back door.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
test_build=no
app=""
for arg in "$@"; do
    case "$arg" in
        --test) test_build=yes ;;
        -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
        *) app="$arg" ;;
    esac
done
app="${app:-$root/src/AppBuilder/Studio for FB.app}"
product="App Builder for FutureBasic"
day="$(date +%Y-%m-%d)"
version="$(tr -d '[:space:]' < "$root/VERSION")"   # App Builder's version (VERSION at the repository's root)
out="$root/dist"
dmg="$out/App-Builder-for-FutureBasic-Lite-$version-$day.dmg"
[ "$test_build" = yes ] && dmg="$out/App-Builder-for-FutureBasic-Lite-$version-$day-TEST.dmg"

fail() { echo "make_dmg: $*" >&2; exit 1; }

[ "$(uname)" = "Darwin" ] || fail "run it on the Mac (it needs codesign and hdiutil)"
[ -d "$app" ] || fail "no app at $app - build Studio for FB in FutureBasic first, or give the app's path"
[ -f "$root/src/Runtime/Logic Engine.incl" ] && [ -d "$root/src/Templates/App" ] || fail "no src/Runtime or src/Templates in $root"

if grep -q "THE TEST KEY" "$root/src/AppBuilder/Licence.incl"; then
    if [ "$test_build" = yes ]; then
        echo "make_dmg: TEST build - the Studio carries the TEST licence key; never publish this DMG"
    else
        fail "the Studio still carries the TEST licence key (src/AppBuilder/Licence.incl, LICENCE_PUBLIC_KEY). Put the
License Server's production public key there and build again - or make a --test DMG that is not published."
    fi
fi

stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
name="$(basename "$app")"
echo "make_dmg: copying $name"
ditto "$app" "$stage/$name"

echo "make_dmg: the runtime and templates into the app (Contents/Resources/Library)"
library="$stage/$name/Contents/Resources/Library"
rm -rf "$library"
mkdir -p "$library"
ditto "$root/src/Runtime" "$library/Runtime"
ditto "$root/src/Templates" "$library/Templates"
find "$library" -name ".DS_Store" -delete

# the version in the app (About App Builder for FutureBasic, Finder's Get Info): FB writes a generic Info.plist
echo "make_dmg: version $version"
plutil -replace CFBundleShortVersionString -string "$version" "$stage/$name/Contents/Info.plist"
plutil -replace CFBundleVersion -string "$version" "$stage/$name/Contents/Info.plist"

if [ -n "${SIGN_ID:-}" ]; then
    echo "make_dmg: signing with $SIGN_ID"
    codesign --force --deep --options runtime --timestamp --sign "$SIGN_ID" "$stage/$name"
else
    echo "make_dmg: signing ad hoc (no SIGN_ID: macOS will ask once, the first time it is opened)"
    codesign --force --deep --sign - "$stage/$name"
fi
codesign --verify --deep --strict "$stage/$name"

if [ -n "${SIGN_ID:-}" ] && [ -n "${NOTARY_PROFILE:-}" ]; then
    first_open="2. Open it. It is signed by Imagery Business Systems and notarized by Apple, so macOS opens it."
else
    first_open="2. Open it. The first time, macOS may say it cannot check the app for malicious software. Then:
   open System Settings, Privacy & Security, scroll to the message about \"$name\", and click Open Anyway.
   macOS asks once; after that the app opens as any other."
fi
cat > "$stage/Read Me First.txt" <<EOF
$product - Lite edition, version $version ($day)

1. Drag "$name" onto Applications.
$first_open
3. The Lite edition is free and needs no licence. Help, Upgrade to Professional... says what Professional adds.

You need FutureBasic to build the apps App Builder makes.
Copyright $(date +%Y) Imagery Business Systems, LLC.
EOF
ln -s /Applications "$stage/Applications"

mkdir -p "$out"
rm -f "$dmg"
echo "make_dmg: making $(basename "$dmg")"
hdiutil create -volname "$product" -srcfolder "$stage" -ov -format UDZO "$dmg" >/dev/null

if [ -n "${SIGN_ID:-}" ] && [ -n "${NOTARY_PROFILE:-}" ]; then
    echo "make_dmg: notarizing (a few minutes)"
    codesign --force --sign "$SIGN_ID" --timestamp "$dmg"
    xcrun notarytool submit "$dmg" --keychain-profile "$NOTARY_PROFILE" --wait
    xcrun stapler staple "$dmg"
fi

# the site: the Lite button downloads this DMG (tools/make_site.py takes the newest release DMG in dist/; never a -TEST one)
site="$(cd "$root/.." && pwd)/imagery-fb-site"
if [ "$test_build" = no ] && [ -f "$dmg" ] && [ -d "$site/.git" ] && command -v python3 >/dev/null; then
    echo "make_dmg: the site, its Lite button downloading the DMG ($site)"
    python3 "$root/tools/make_site.py" "$site" >/dev/null
    echo "  to publish it:  cd \"$site\" && git add -A && git commit -m \"App Builder for FutureBasic Lite $version\" && git push"
    echo "  then merge on GitHub; the page: https://thomasgpeters.github.io/imagery-fb-site/app-builder/lite.html"
fi

echo "make_dmg: done"
echo "  $dmg"
echo "  $(du -h "$dmg" | cut -f1), sha256 $(shasum -a 256 "$dmg" | cut -d' ' -f1)"
