#!/usr/bin/env python3
"""
check_tag_limits - test only: the generated apps' view tags stay under FutureBasic's limit.

    check_tag_limits.py

FB's tags run "1 through 1000000" (the nibview page). A tag over it is taken for an object, so FB's tag
functions (ViewAddSubview, ViewSetFrame, ...) send a message to that address and the app crashes at launch:
the maps at 1400000 (RecordMapMake) and the tiles at 1100000 (RecordTilesBuild) did (author, 2026-12-12).

Checks, in src/Runtime and src/AppBuilder:
  - every numeric constant over 1000000 is one of the few that never reach an FB tag function (ALLOWED);
  - the ranges made from a base (tiles, part navigators, maps, notes, Row Editor) end under the limit and do
    not overlap.
"""
import os,re,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT=1000000
ALLOWED={
    '_shellRowLinkBase': 'a row link button tag: set and read in Cocoa only (App Shell.incl)',
    '_xibRowLinkTag': "the row link button's placeholder tag in a List XIB, replaced in Cocoa",
    '_BODY': 'not a tag: a byte count',
}
consts={}
bad=[]
for d in ('src/Runtime','src/AppBuilder'):
    for f in sorted(os.listdir(os.path.join(ROOT,d))):
        if not f.endswith('.incl'): continue
        text=open(os.path.join(ROOT,d,f),newline='').read().replace('\r','\n')
        for m in re.finditer(r'^\s*(_[A-Za-z]\w*)\s*=\s*(\d+)\b',text,re.M):
            name,value=m.group(1),int(m.group(2))
            consts.setdefault(name,value)
            if value>LIMIT and name not in ALLOWED: bad.append(f'{d}/{f}: {name} = {value} is over the tag limit {LIMIT}')
def c(n):
    if n not in consts: bad.append(f'{n} not found'); return 0
    return consts[n]
ranges=[
    ('tiles', c('_tilesTagBase'), c('_tilesTagBase')+c('_tilesMaxPages')*c('_tilesTagsPerPage')),
    ('part navigators', c('_shellPartNavBase'), c('_shellPartNavBase')+100*c('_shellPartNavPerPage')),
    ('Row Editor and settings', 960000, 960999),
    ('maps', c('_recordMapTagBase'), c('_recordMapTagBase')+9999),
    ('notes', c('_shellNoteTag'), c('_shellNoteTag')+1),
    ('cards, titles, footers', c('_shellCardTagOffset'), c('_shellCardFooterOffset')+c('_pagePartListOffset')+c('_pagePartTagLast')+100),
]
# the tiles' last tag on their last page: the switch, the area, four per tile
if c('_tilesMaxPages')>0 and 10+4*c('_tilesMax')>c('_tilesTagsPerPage'): bad.append('tiles: a page needs more tags than it has')
if 3>c('_shellPartNavPerPart'): bad.append('part navigators: three tags a part (Previous, n of N, Next)')
for name,lo,hi in ranges:
    if hi>LIMIT: bad.append(f'{name}: {lo} to {hi} goes over the tag limit {LIMIT}')
ordered=sorted(ranges,key=lambda r:r[1])
for a,b in zip(ordered,ordered[1:]):
    if a[2]>b[1]: bad.append(f'{a[0]} ({a[1]} to {a[2]}) overlaps {b[0]} ({b[1]} to {b[2]})')
gen=open(os.path.join(ROOT,'src/AppBuilder/App Generator.incl'),newline='').read().replace('\r','\n')
m=re.search(r'navTag = (\d+) \+ index \* (\d+) \+ part \* (\d+)',gen)
if not m or tuple(map(int,m.groups()))!=(c('_shellPartNavBase'),c('_shellPartNavPerPage'),c('_shellPartNavPerPart')):
    bad.append("App Generator.incl's navTag does not match App Shell.incl's _shellPartNavBase / PerPage / PerPart")
for b in bad: print('FAIL ',b)
for name,lo,hi in ordered: print(f'      {name}: {lo} to {hi}')
print(f'check_tag_limits: {len(bad)} failed')
sys.exit(1 if bad else 0)
