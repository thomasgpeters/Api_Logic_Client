#!/usr/bin/env python3
"""Responsive window design in the Studio's XIBs (author, 2026-12-05: "buttons should float right, and fields should
scale. Logo should float left. stuff like that matters when it comes to UX design").

In every XIB under src/AppBuilder, each view's autoresizing mask is checked:
- a push button (not a checkbox or radio) floats right: flexibleMinX, never widthSizable;
- an editable text field or search field scales: widthSizable - or, a short field of a fixed size (a postcode),
  slides right pinned to its row's right edge: flexibleMinX (author, 2026-12-05: "state and postal code can remain the
  same width ... as if they're pinned to the right, and the city field scales");
- the logo (an image view at the page's top left, under the root view) floats left: flexibleMaxX;
- the page card (a box under the root view) uses the whole window: widthSizable and heightSizable (author, 2026-12-05:
  "we're not using the whole window for the white tile/card view"), and the page's buttons under it keep to the
  bottom: flexibleMaxY;
- a view with a mask, in a XIB that uses Auto Layout, is marked fixedFrame="YES" next to
  translatesAutoresizingMaskIntoConstraints="NO": that pair is how Xcode writes "Layout: Autoresizing Mask"; without
  fixedFrame the view has no constraints and no mask at run time, and never moves (author, 2026-12-05).
And in every XIB under src/ (the skipped ones too: ibtool compiles every XIB in a project's resources), each id is
used once: two elements with one id and ibtool refuses the document ("Multiple elements have the IDs ...") and the
build stops copying the resources (PagesView.xib, 2026-12-08: the Add Text... button reused the list cell's ids).
Run: python3 tools/check_xib_layout.py [files...]; exit 1 on a problem.
"""
import sys, glob, os, re, collections
import xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'AppBuilder')
# buttons that are deliberately not on the right: the page's left-hand actions
LEFT_BUTTONS = set()
# XIBs in the project's resources that nothing loads (FB editor leftovers), and ProjectTileView.xib, a draft tile item
# whose buttons are the tile's own (BACKLOG UI-2)
SKIPPED = {'Button.xib', 'TextField.xib', 'Label.xib', 'View.xib', 'Window.xib', 'AttributeDetailView.xib',
           'ProjectTileView.xib'}


def mask(e):
    m = e.find('autoresizingMask')
    return set() if m is None else {k for k, v in m.attrib.items() if v == 'YES'}


def check(path):
    problems = []
    tree = ET.parse(path)
    parents = {c: p for p in tree.iter() for c in p}
    roots = [v for v in tree.getroot().find('objects') if v.tag in ('customView', 'view')]
    autolayout = tree.getroot().get('useAutolayout') == 'YES'
    for e in tree.iter():
        name = f"{os.path.basename(path)}: {e.tag} {e.get('id')}"
        m = mask(e)
        if e.find('autoresizingMask') is None:
            continue
        if autolayout and e.get('translatesAutoresizingMaskIntoConstraints') == 'NO' and e.get('fixedFrame') != 'YES':
            problems.append(f'{name}: its mask is ignored - fixedFrame="YES" (Size inspector, Layout: Autoresizing Mask)')
        if e.tag == 'button':
            cell = e.find('buttonCell')
            kind = cell.get('type') if cell is not None else ''
            if kind in ('check', 'radio') or e.get('id') in LEFT_BUTTONS:
                continue
            if parents.get(parents.get(e)) in roots and 'flexibleMaxY' not in m:
                problems.append(f'{name}: a page button keeps to the bottom, under the card - flexibleMaxY')
            if 'flexibleMinX' not in m or 'widthSizable' in m:
                problems.append(f'{name} ("{cell.get("title") if cell is not None else ""}"): a button floats right - flexibleMinX, not widthSizable')
        elif e.tag in ('textField', 'searchField'):
            cell = e.find('textFieldCell') if e.tag == 'textField' else e.find('searchFieldCell')
            if cell is not None and cell.get('editable') == 'YES' and 'widthSizable' not in m and 'flexibleMinX' not in m:
                problems.append(f'{name}: a field scales (widthSizable), or keeps its size pinned right (flexibleMinX)')
        elif e.tag == 'box' and parents.get(parents.get(e)) in roots:
            if not {'widthSizable', 'heightSizable'} <= m:
                problems.append(f'{name}: the page card uses the whole window - widthSizable and heightSizable')
        elif e.tag == 'imageView':
            p = parents.get(parents.get(e))
            if p in roots and 'flexibleMaxX' not in m:
                problems.append(f'{name}: the logo floats left - flexibleMaxX')
    return problems


def duplicate_ids(path):
    """Every element id once in a XIB (ibtool refuses a document with an id twice)."""
    ids = collections.Counter(re.findall(r'\bid="([^"]+)"', open(path, encoding='utf-8').read()))
    return [f'{os.path.relpath(path)}: the id "{k}" is used {n} times - ibtool refuses the document' for k, n in
            sorted(ids.items()) if n > 1]


def main():
    files = sys.argv[1:] or sorted(f for f in glob.glob(os.path.join(ROOT, '*.xib')) if os.path.basename(f) not in SKIPPED)
    problems = [p for f in files for p in check(f)]
    every = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, '..', '**', '*.xib'), recursive=True))
    problems += [p for f in every for p in duplicate_ids(f)]
    for p in problems:
        print(p)
    print(f'check_xib_layout: {len(files)} XIBs, {len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
