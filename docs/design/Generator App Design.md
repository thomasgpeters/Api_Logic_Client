# Generator App — Design

The generator itself (this repo's `src/AppBuilder/` project; product name to be
decided) is a **macOS-only** FutureBasic app. The generated apps are described
in `App Shell Design.md`.

## Where things live

The app bundle is immutable: nothing is ever written inside the `.app`.
Everything the app creates lives in its Application Support folder,
`~/Library/Application Support/App Builder for FutureBasic/`.

| What | Where | Notes |
|---|---|---|
| Runtime templates, XIB templates | inside the app bundle (`Contents/Resources`) | read-only, versioned with the app |
| **Workspace** | `~/Library/Application Support/App Builder for FutureBasic/workspace/` | one folder per project; *Model → Show Workspace in Finder* opens it (`~/Library` is hidden in Finder) |
| Settings | `~/Library/Application Support/App Builder for FutureBasic/Settings.plist` | non-secret configuration (below) |
| Secrets | macOS **Keychain** (`Security/SecItem.incl`) | API keys, tokens, passwords — never in a file |
| Logs, caches | `~/Library/Application Support/App Builder for FutureBasic/Logs`, `Caches` | safe to delete |

In code: `AppSupportFolderURL`, `ProjectFolderURL`, `ShowWorkspaceInFinder`
(`src/AppBuilder/Project Actions.incl`). The folder name is `Api_Logic_Client`
until a product name is chosen.

### Workspace layout

```
~/Library/Application Support/App Builder for FutureBasic/
├── Settings.plist             (planned)
└── workspace/
    ├── <Project>/             one project = one git repository (Project Workspace.incl)
    │   ├── Project.json           settings: name, model source, base URL, user name - never passwords
    │   ├── Design.json            the designer's adjustments
    │   ├── Database/              the project's copy of its SQLite database - the model source
    │   ├── .git/                  (planned)
    │   └── FBapp/                 the generated FutureBasic app
    │       ├── <Project>.fbeproj      FB project: Settings2.plist (template, kept) + data.fbproj (regenerated)
    │       ├── <Project>.main         main program (regenerated, kept short)
    │       ├── EventHandlers.incl, Menus.incl, Windows.incl   starting templates, created only if missing
    │       ├── Model.json, *.xib, …   generated (regenerated)
    │       ├── <Entity> Binding.incl  generated (regenerated)
    │       └── <Entity> Hooks.incl    hand-edited, created only if missing (planned)
    └── …
```

## Settings (Application Support)

Non-secret values in `Settings.plist`; each secret is a Keychain item the
plist refers to by name.

| Group | Settings | Secret (Keychain) |
|---|---|---|
| Workspace | recent projects | — |
| Git | user name, email, default branch, remotes per project | — |
| GitHub | account, default owner/organization, visibility for new repos | personal access token |
| Generic Git | remote URL, auth method (HTTPS / SSH key path) | HTTPS password or token |
| ALS / APIs | server URL per project, login path | password / token |
| AI / LLMs | provider, endpoint, model name | API key |
| Email (notifications) | SMTP host, port, TLS, sender address | SMTP password |

New services follow the same pattern: one settings group, secrets in the Keychain.
A Settings window edits all groups; secrets are written to and read from the
Keychain only, never shown in full after entry.

## Git and GitHub

- **Git operations** run the system `git` (`/usr/bin/git`, from the Xcode command
  line tools) through `Task.incl` (NSTask) inside the project folder: init,
  status, add, commit, branch, fetch, pull, push. Output is captured and shown.
- **Generic Git**: any remote URL (HTTPS or SSH). HTTPS credentials come from the
  Keychain; SSH uses the user's existing keys.
- **GitHub**: the REST API over `URLSession` with the Keychain token — create a
  repository, list repositories, open a pull request. Pushing and pulling go
  through `git` like any other remote.
- Generating a project can optionally `git init` it and commit the generated
  files, so every regeneration is a reviewable diff.

**Decided (author, 2026-12-05):** Git is a setting, on or off, and works the same with GitHub or a generic git
server (the author runs the App Store app Git Server on the Mac: HTTP, basic authentication). The server's base URL is in App Builder's Settings; each project names its
own repository (`Project.json`), so each generated app has its own. Generate App commits (and pushes) what it wrote.
Backlog: *Git for generated apps*.

## Open questions

- Product name (and therefore the Application Support folder and bundle id).
- Minimum macOS version.
- Whether the workspace can hold non-generated FB projects (e.g. Test_Xib_View).
