# Web app template (Web Toolkit for FutureBasic 0.9)

The starting point of every web app made with the toolkit. Copy this folder, write your page in `Pages.incl`, and
leave the rest alone: it is the toolkit, the same in every app.

## Run it, step by step

You need FutureBasic 7. nginx only when the app goes on a server (below).

1. **Copy this folder** in Finder and name the copy after your app (for example `My Web App` on your Desktop).
2. **Build and run** `Web App.fbeproj` in FutureBasic.
   You should see a small window titled *My Web App*: *Serving http://127.0.0.1:8090/ - and nginx on 127.0.0.1:9010*,
   and two seconds later *0 requests answered, 0 sessions open* (refreshed every two seconds). The app answers
   browsers itself: its page, `web.js` and `web.css` are inside it.
3. **Open** http://127.0.0.1:8090/ (or click *Open in Browser* in the app's window).
   You should see the heading *My Web App*, a line of text, a card with *Your name* (Jane Outerbridge), a *Greet*
   button, and a *Theme* drop-down. Click *Greet*: *Hello, Jane Outerbridge - from FutureBasic.* appears, and the page
   does not reload. The app's window counts the requests and the session.
4. **On a server**, put nginx in front (HTTPS, a public address): `brew install nginx` once (Homebrew's own nginx
   service need not run), then in Terminal, in the copied folder:

   ```
   cd ~/Desktop/"My Web App"
   nginx -c "$PWD/nginx.conf" -p "$PWD"
   ```

   It prints nothing when it starts; the same pages are on http://127.0.0.1:8088/.
5. **Change the page**: in `Pages.incl`, change the heading in `BuildPage`; quit the app, run it again, reload the
   browser. Your change is there.

To stop: quit the app (Command-Q, or Quit from its Dock icon: closing its window keeps it serving, with no window to
bring back), and stop nginx in the same folder:

```
nginx -s stop -c "$PWD/nginx.conf" -p "$PWD"
```

## When something goes wrong

| You see | Why, and what to do |
|---|---|
| A red band: *The server did not answer* | the app stopped (or nginx did): run the app; a reload tells which (next row) |
| *502 Bad Gateway* in the browser | nginx is running but the app is not: run the app |
| *This site can't be reached* | nginx is not running: step 3 |
| nginx: *bind() to 127.0.0.1:8088 failed (48: Address already in use)* | an nginx from before is still running: stop it (above), in the folder it was started from, then start again |
| nginx: *open() ... fastcgi_params failed* | start nginx from inside the copied folder (`cd` first): `fastcgi_params` sits beside `nginx.conf` |
| nginx: *command not found* | Homebrew's folder is not in Terminal's path: run `brew --prefix`, and call `$(brew --prefix)/bin/nginx` |
| The window: *Could not listen on 127.0.0.1:9010 ... is the port in use?* | another copy of the app (or another FastCGI program) is running: quit it |
| The window: *The app could not start* | `AppStarting` in `Pages.incl` returned NO: tick *Log to NSLog* and look at the NSLog window |
| The page loads but clicks do nothing | reload the page; if it persists, tick *Log to NSLog* in the app's window and send the log |

nginx writes its own errors to `nginx-error.log` in the folder.

## Your page (`Pages.incl`)

- `AppTitle`, `AppStarting` (open the database, declare the rules; returning NO stops the app);
- `BuildPage`: the widgets, and `WebOn` for each event;
- the event functions, and the page's lifecycle (shown, hidden, visible, leaving, the session's end).

`Server Window.incl` starts the FastCGI server on 127.0.0.1:9010 (and answers browsers on 127.0.0.1:8090) and shows you
what it's doing; the app keeps serving after you close its window. Its icon in the menu bar (`MenuBarIcon.png`: put your
own 44 x 44 PNG over it) has the app's menu: Open, Stop / Start, Show Control Window, Start at Login, About, Quit. If you'd like your pages bound to a database through business rules, add
`Web Binding.incl` and LogicBank for FutureBasic (`../../WebToolkitExample` shows how).

## On a server Mac

- **Keep it running**: `com.example.webapp.plist` is a LaunchAgent. Set the path to your built app in it, copy it to
  `~/Library/LaunchAgents/`, and load it with
  `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.example.webapp.plist`. It starts when you log in, and
  again if it stops.
- **Outside your own network**: put nginx's `server` block in nginx's own configuration and add HTTPS (Let's Encrypt).
  Version 0.9 has no sign-in: keep it inside your network until your app has one (README, Known limitations).
