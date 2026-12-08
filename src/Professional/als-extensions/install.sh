#!/usr/bin/env bash
# Copyright (c) 2026 Imagery Business Systems, LLC.
# SPDX-License-Identifier: MIT
# App Builder for FutureBasic, Professional: install its endpoint into an API Logic Server project, once per project.
#
#   src/Professional/als-extensions/install.sh /path/to/your-als-project
#
# Copies api_discovery/imagery_save_all.py into the project's api/api_discovery/, where ALS loads every file that defines
# add_service() at start: POST /api/imagery/save-all, a page's Save as one transaction (the header and its rows, the rules
# in the same commit). The project's own files are not edited. Restart the server afterwards. Idempotent; run it again
# after `genai-logic rebuild-from-database` if the folder was replaced. Without it, the app saves one request at a time.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT="${1:-}"
[[ -n "$PROJECT" && -d "$PROJECT" ]] || { echo "usage: $0 /path/to/your-als-project" >&2; exit 1; }
[[ -d "$PROJECT/api/api_discovery" ]] || { echo "error: $PROJECT/api/api_discovery is missing: is this an API Logic Server project?" >&2; exit 1; }
cp -v "$HERE/api_discovery/imagery_save_all.py" "$PROJECT/api/api_discovery/imagery_save_all.py"
echo "Installed. Restart the server: its log then shows '/api/imagery/save-all (one Save, one transaction)'."
