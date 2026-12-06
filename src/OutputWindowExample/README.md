# Output Window - which window FB's tag functions look in

A FutureBasic demo with three windows, each laid out in its own XIB. It shows FB's *output window*: the one window where
`fn ControlStringValue( tag )`, `ControlSetStringValue`, `button`, `textfield` and the other tag functions look for a
tag. Then it shows the habit that makes code safe from it.

MIT License. Copyright (c) 2026 Imagery Business Systems, LLC.

## The files

| File | What it is |
|---|---|
| `Output Window.fb` | the page: the three windows, the buttons, the reads - build this one |
| `Output Window.incl` | the habit, as four small functions you can copy into your own projects |
| `Main.xib` | window 1: a **Name** field (tag 10), two lines that report, six buttons |
| `Inspector.xib` | window 2: a **Note** field that has tag 10 too |
| `Settings.xib` | window 3: a **Server** field (tag 30) - no tag 10 at all |

Open `Output Window.fb` in FB and build it as a single file; the include and the XIBs sit beside it (FB finds them
there, as in its own Tabless TabView example).

## What the output window is

FB keeps one window as the *output window*. A tag function looks there and nowhere else:

```
name = fn ControlStringValue( 10 )      // tag 10 in the output window - not in "my" window
```

Three things to know:

1. **`window` and `nibwindow` make the window they open the output window.** Open a Settings window and every tag
   read after it looks in Settings.
2. **It stays so** until something changes it (`window`, `nibwindow`, `WindowSetOutput`).
3. **Code that runs later runs with whatever is current then.** A timer, a server's answer (an URLSession handler
   moved to the main thread), a callback - none of them knows which window was current when the work began.

A tag is a number. The same number in two windows is allowed, so a read in the wrong window can fail two ways:

| The output window has... | `fn ControlStringValue( 10 )` gives |
|---|---|
| its own tag 10 (the Inspector) | **the wrong text, with no error** - the Inspector's note |
| no tag 10 (Settings) | FB's alert: **"Invalid tag. Control 10 does not exist in window 3."** |

The second is the alert generated apps showed on 2026-12-06 ("Control 102 does not exist in window 90", then "window
91": the Settings and Sign In windows). The first is worse: nothing tells you.

## Try it

The line under the Name field shows the output window after every event, and which window the event came from. It
is written by naming the main window (below), so it changes nothing it reports on.

1. **Read Name.** -> *Now, the naive read looked in window 1 and found: Alfreds Futterkiste.* All is well while there
   is one window.
2. **Open Inspector**, then click **Read Name** in the main window. Watch the output line: which window is current
   now decides what the read finds. If it is window 2, the read gives *A note in the Inspector* - no error.
3. **Open Settings**, then **Read Name**. If the output window is 3: FB's *Invalid tag* alert.
4. **Read Name Safely**, whatever is open. -> Always *Alfreds Futterkiste*: it names window 1.
5. **Answer in 2 Seconds**, then click in the Inspector or Settings before the 2 seconds are up. The read runs from a
   timer, as a server's answer would: it finds whatever the output window is by then.
6. **Answer Safely in 2 Seconds**, the same clicks. -> The Name, every time.

Steps 2 and 3 depend on what FB does with the output window when you click in a window; the output line shows you.
Steps 1, 4 and 6 do not: that is the point.

## The habit: name the window

`Output Window.incl`:

```
// around several calls
before = fn OutputWindowBegin( _mainWindow )   // window 1 is the output window from here ...
name = fn ControlStringValue( _nameField )
ControlSetStringValue( _statusLabel, @"Read." )
fn OutputWindowEnd( before )                   // ... to here: the window before is back

// one call
name = fn OutputWindowStringValue( _mainWindow, _nameField )
fn OutputWindowSetStringValue( _mainWindow, _statusLabel, @"Saved." )
```

- `OutputWindowBegin` makes the window you name the output window and returns the one that was.
- `OutputWindowEnd` puts that one back, so the code around yours sees no change. It leaves things alone when that
  window has been closed since.
- `WindowSetOutput( tag )` (FB's Cocoa toolbox) only changes the output window. The `window output tag` statement
  also shows the window (or hides it, for a negative tag), so it is not used here.

Use it wherever code can run while another window is current:

- in anything a timer, a network answer or a callback runs (`timerbegin`, an URLSession handler after
  `dispatchmain`);
- in a window's own code, around its own controls, when it is not the app's main window (a Settings or Sign In
  window);
- right after opening a window with `window` / `nibwindow`, when the code goes on to touch the window it came from.

## In App Builder's generated apps

The same rule is built into the runtime, in both editions:

- **Lite and Professional:** every answer of the data layer (lists, saves, deletes, sign-in) reaches the pages through
  `AppDataAnswer` (`App Data Lite.incl`, `App Data Professional.incl`). It makes the app's window the output window
  while the page handles the answer, then puts the one before back (`AppOutputBegin` / `AppOutputEnd`, the same pair
  as this example's include). `App Shell.incl` names that window (`gAppDataOutputWindow`) when it builds it.
- **The pages' own reads:** the generated pages read the Form to know whether it has a change - on every event, and on
  every edit in any window (typing in Sign In too, through a text-change notification). `AppPageFormRecord` and
  `AppPagesDoDialog` name the app's window the same way.
- **The Settings window** (Lite: the database's folder; Professional: the server's address) and the **Sign In
  window** (Professional) hand output back to the app's window as soon as they are built, and set it to themselves
  only while they read their own fields (`AppSettingsOutputBegin` / `End`, `AppSignInOutputMain`).

Lite's data layer answers at once (SQLite on the same thread), so a stale output window is rarer there than in
Professional, where answers come from the server later; the code is the same so both are safe.

## The XIBs

Plain windows in Interface Builder's autoresizing layout, as in the Responsive Window example: the fields widen with
the window, the buttons keep to the bottom right. The tags are set in the Attributes inspector (Tag); the window's
number is not in the XIB - the program gives it (`nibwindow 2, @"Inspector"`).
