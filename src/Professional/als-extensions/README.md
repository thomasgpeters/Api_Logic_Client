# API Logic Server extensions for App Builder for FutureBasic (Professional)

Installed once per ALS project:

```bash
src/Professional/als-extensions/install.sh /path/to/your-als-project
```

then restart the server. ALS loads every file in its project's `api/api_discovery/` at start, so nothing in the
project is edited.

| File | What it adds |
|---|---|
| `api_discovery/imagery_save_all.py` | `POST /api/imagery/save-all`: a designed page's Save (a header and its rows, any entities) as one transaction, the project's LogicBank rules in the same commit. The request, the answer and what it relies on in ALS: the file's header, and `docs/features/PAGE_EDITS_FEATURE.md` |

Tests: `tools/check_save_all.py` (the core on LogicBank's rules, no server) and `tools/check_save_all.py --live URL` (a
running server with the endpoint installed).

MIT License. Copyright (c) 2026 Imagery Business Systems, LLC.
