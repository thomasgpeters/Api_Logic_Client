#!/bin/sh
# run_tests.sh - the app's automated tests, from Terminal or the Imagery Testing Harness (testharness.json)
#
#     sh run_tests.sh                    every entity
#     sh run_tests.sh --only Customer    one entity's tests
#
# Build the Tests project (the .fbeproj in this folder) in FutureBasic first: FutureBasic builds the test app here.
# The test app runs, writes Results.txt beside it and quits; this prints the results and fails when a test failed.
# A Professional app whose server signs in: APP_TEST_USER=... APP_TEST_PASSWORD=... sh run_tests.sh
#
# Written by App Builder for FutureBasic (a template: copied only when missing).

here=$(cd "$(dirname "$0")" && pwd)
app=""
for candidate in "$here"/*.app; do
    if [ -d "$candidate" ]; then app=$candidate; break; fi
done
if [ -z "$app" ]; then
    echo "No test app in $here: open the Tests project (.fbeproj) in FutureBasic and build it first."
    exit 2
fi
exe=$(/usr/libexec/PlistBuddy -c "Print :CFBundleExecutable" "$app/Contents/Info.plist" 2>/dev/null)
if [ -z "$exe" ]; then exe=$(ls "$app/Contents/MacOS" | head -n 1); fi
results="$here/Results.txt"
rm -f "$results"
"$app/Contents/MacOS/$exe" --quit --results "$results" "$@" >/dev/null 2>&1
if [ ! -f "$results" ]; then
    echo "The test app wrote no results ($results)."
    exit 2
fi
cat "$results"
grep -q '^Done: .* 0 failed' "$results"
