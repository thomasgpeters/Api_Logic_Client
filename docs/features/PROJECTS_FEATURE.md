# Projects: Open Project and Recent Projects

**Where:** `src/AppBuilder/Project Workspace.incl` (folders, `Project.json`),
`Recent Projects.incl` (the list), `Project Actions.incl` (`OpenProject`,
`OpenRecentProject`, `OpenProjectSettingsFile`, `LoadModelFile`), `WelcomeView.xib`
(Open Project… button tag 101, Recent Projects table tag 102), *Model* menu.

## How it works

A project is its folder, `workspace/<project>/`:

| File | Holds |
|---|---|
| `Project.json` | `name`, `source` (the SQLite database or metadata JSON), `baseURL`, `userName` — never passwords |
| `Design.json` | the designer's adjustments |
| `FBapp Lite/`, `FBapp Professional/` | the generated FutureBasic app, one folder per edition (Edition.incl `EditionFolderURL`; a project's earlier `FBapp/` is moved to the folder of the edition that built it, author 2026-12-11) |
| `WebApp Lite/`, `WebApp Professional/` | the web app (Web Generator.incl) |
| `Tests Lite/`, `Tests Professional/` | the app's tests (App Tests Generator.incl) |

**Opening a project** reads `Project.json`, sets the project name, clears the
connection fields, then reopens the model from `source`. Loading a model (from
a project or from *Open SQLite Database…* / *Open Metadata JSON…*) always does the
same four things after the model is read: saved connection fields fill the empty
ones, `Design.json` is applied, `Project.json` is saved, and the project moves to
the top of Recent Projects.

**If the model file has moved**, an alert offers *Locate…*; the chosen file becomes the
new `source`.

**Recent Projects** — `~/Library/Application Support/App Builder for FutureBasic/Recent Projects.json`,
newest first, at most 10, one entry per `Project.json` path:

```json
[ { "Project": "Northwind", "Model": "db.sqlite", "path": ".../Northwind Project/Project.json" } ]
```

`Project` and `Model` are the table's column identifiers, so the list is the table's
data as is. Shown on the Welcome view (double-click opens); *Project → Recent Projects*
returns to the Welcome view; *Project → Clear Recent Projects* empties it.

## Tiles, search, the default view (2026-11-29)

Author: "it would be better to have tiles in a grid ... keep both and let the user select in the preferences, and we
need a way to search"; each tile "an icon, the app name and the short description ... small text: created and the
author's name; the icon represents the target"; "default project view"; "three columns".

- `Project Tiles.incl`: the search field and a List / Tiles switch at the right of the card's title row; the tiles,
  three across, over the table's place in the same card. A tile: the target's icon (`desktopcomputer`, `server.rack`,
  `iphone`) with the name beside it, bold; the tag-line (else the About text's start) with a pencil that edits it in
  place (saved to that project's `Project.json` as its tag-line); a calendar and the day, a person and the author. FB, as the
  generated apps' `Record Tiles.incl`; a few `cln` lines place the views in the card and read the click count.
- The table stays the list of record: a tile's click selects the same row, so every command on the table's selection
  works on a tile; a right-click on a tile picks it first (a local event monitor finds the tile under the mouse,
  `ProjectTilesWatchRightClicks`) and opens the list's own menu (`_mRecentContext`, attached to each tile's panel,
  click area and name), so its commands need no code of their own; a click on the tile's name (a borderless button over the tile's clear button, as the pencil is) or a
  double-click opens. `RecentProjectPath` reads what the table shows (it is filtered).
- `Settings Window.incl`: *App Builder → Settings…* (⌘,), the Workspace (user default `Workspace Path`, read by
  `StudioWorkspaceURL` in `Studio Library.incl`; not set: Application Support's `workspace`; Choose…, Default, Show
  in Finder; author, 2026-12-05) and the Default project view (user default `Projects View`);
  Tiles until the user chooses (author, 2026-11-29). The tiles sit in the Welcome page's white rounded card, where the
  list sits (the card's content view; no background of their own). A tile's fill is a little lighter than the
  window's background but not white (`ProjectTilesFillColor`: light mode halfway to white, dark mode a shade above the card).
- `Project.json` gains `created`, `author` (`NSFullUserName`) and `target` (Project Workspace.incl); older projects
  show their folder's creation date. The list keeps 200 projects (was 10).
- Not yet: the right-click menu on a tile (pick the tile, then the Project menu); a way to set a project's target to
  mobile (the value is kept and shown when set); API Logic Server's own logo for enterprise apps (theirs to give).

## Commands

| Command | Key | Does |
|---|---|---|
| Open Project… | ⇧⌘O | open panel in the workspace, choose a `Project.json` |
| Recent Projects | | back to the Welcome view |
| Clear Recent Projects | | empties the list |
| Welcome: Open Project… button | | same as the menu |
| Welcome: double-click a recent project | | opens it |

## Decisions
- The project file is `Project.json` (not a document type): KISS; an `.alcproj`
  document type with Finder double-click can come later.
- A project created by fetching `/metadata` from a server has no `source` yet; opening
  it says so. The ALS edition will store the server URL as the source.

## Verify on a Mac
- [ ] Welcome view shows the Open Project… button and the Recent Projects table
- [ ] ⌘D a database → it appears in Recent Projects; quit and relaunch → still listed
- [ ] Double-click it → the model, adjustments and connection fields come back
- [ ] Rename the database → opening asks to locate it; the new path is saved
