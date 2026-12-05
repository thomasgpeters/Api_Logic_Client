# Draft post for the FutureBasic list - Responsive Window (a XIB example)

A short post with one small example (author, 2026-12-05: "a lot of guys use hand coded UI in FutureBASIC and shy away
from xib design"). The example is `src/ResponsiveWindowExample/`: one `.fb`, its `Window.xib`, a README. Plain text,
no attachment: the folder goes on a page the post links to (the list's storage fills up).

Before sending: build and run it on the Mac (TEST_SCENARIOS H-10); put the folder where the list can download it
(the site, `tools/make_site.py`, or the repository if it is public) and replace `[link]`; replace `[your name]`.

---

**Subject:** A window laid out in a XIB that follows its size - a small example

Hi all,

Most of us build windows by hand: a CGRectMake for every control, and the arithmetic again on resize (or a window
that never resizes). I've been moving my own FB apps to XIB windows, and the difference is worth sharing, so here is
the smallest example I could make.

Responsive Window: one .fb file (about 50 lines), one Window.xib, and a README. A window with a white tile titled
Customer - an address and contact information - and a Save button. Run it and resize the window: the tile fills it,
the fields widen and narrow, State and Postcode keep their size at the right of the City row, and Save stays at the
bottom right. There is not a single CGRectMake in the code: nibwindow loads the window, and the code
answers the click (the button just says "You clicked Save" and its tag).

What makes it work is two things you set once in the XIB:

1. Nesting. The white tile (a box) holds two plain group views, Address and Contact Information, each a heading over
   its fields. Each field follows its group, each group follows the tile, and a whole section moves as one.

2. The autoresizing mask on each view - the struts and springs in Xcode's Size inspector, with that inspector's
   Layout set to Autoresizing Mask (otherwise the mask is ignored). The rules I use:
   - form fields scale (width sizable); the label beside a field stays left
   - a field of a fixed size (State, Postcode) slides right, pinned to its row's right edge, while City scales
   - the tile fills the window; its title sits above it, outside it
   - the window's buttons float right and keep to the bottom, outside the tile
   - a group of fields scales with the width and keeps to the top

The README has the hierarchy drawn out and the full list of rules, including a few that cost me time (Cocoa shares
the growth among flexible margins in proportion to their sizes, so views meant to stay together drift apart unless
they share a group), and how to put tabs in the XIB the same way (Bernie's Tabless TabView example shows it).

[link]`; replace `[your name]`.

---

**Subject:** A window laid out in a XIB that follows its size - a small example

Hi all,

Most of us build windows by hand: a CGRectMake for every control, and the arithmetic again on resize (or a window
that never resizes). I've been moving my own FB apps to XIB windows, and the difference is worth sharing, so here is
the smallest example I could make.

Responsive Window: one .fb file (about 70 lines), one Window.xib, and a README. Run it and resize the window. The
card fills the window, the fields widen, the buttons stay at the bottom right, the logo stays at the top left, and
the Notes field grows both ways. There is not a single CGRectMake in the code: nibwindow loads the window, and the
code answers the clicks - each button just says "You clicked Save" and its tag.

What makes it work is two things you set once in the XIB:

1. Nesting. The window holds a card (a box), the card holds a white tile, the tile holds a tab group, the tab group
   holds the fields. Each view follows the one it is in.

2. The autoresizing mask on each view - the struts and springs in Xcode's Size inspector, with that inspector's
   Layout set to Autoresizing Mask (otherwise the mask is ignored). The rules I use:
   - buttons float right (left margin flexible), and the window's own buttons keep to the bottom, outside the card
   - text fields scale (width sizable); a label beside a field stays left
   - the logo floats left
   - the card and the tile use the whole window (width and height sizable)

The tabs are a segmented control over a tabless NSTabView in the XIB, so switching tabs is one line:
TabViewSelectItemAtIndex( _tabView, fn SegmentedControlSelectedSegment( _tabs ) ). Bernie's Tabless TabView example
showed the way; give the tab view a number in its Identifier field and FB uses it as the tag.

The README has the hierarchy drawn out and the full list of rules, including a few that cost me time (Cocoa shares
the growth among flexible margins in proportion to their sizes, so views meant to stay together drift apart unless
they share a container).

[link]

Free, MIT. Questions and better ways welcome.

[your name]
