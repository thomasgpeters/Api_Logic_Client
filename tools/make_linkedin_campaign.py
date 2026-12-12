#!/usr/bin/env python3
"""
make_linkedin_campaign - the LinkedIn campaign's graphics (docs/posts/LinkedIn Campaign - Start With Your Data.md).

    make_linkedin_campaign.py            the SVGs and their PNGs (1200 x 1200, drawn at 2x) in docs/posts/campaign/

Post 1, "Don't start with an empty page": snippets on the left, the whole app (a real Northwind screenshot) on the right.
Post 2, "Cocoa, without the climb": the usual climb against a working app on day one, and real FutureBasic from the
generated app's EventHandlers.incl. Post 3 uses the line-drawing animation (author, 2026-12-12: "I will use the
animation for the third").

The pictures are the repository's own screenshots and logos, embedded; the PNGs come from tools/svg_to_png.js
(Chromium). Edit this script, not the SVGs.
"""
import base64,html,os,subprocess,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'docs','posts','campaign')
W=H=1200
SANS="-apple-system, 'SF Pro Display', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO="'SF Mono', Menlo, 'DejaVu Sans Mono', monospace"
# the campaign's line (author, 2026-12-12: "Custom business applications. Software based on your business data, rapid
# application development, at your fingertips.")
TAGLINE='Custom business applications from your own data. Rapid application development, at your fingertips.'
BLUE='#2f7bf5'; SKY='#9cc3ff'; SOFT='#b9c6e4'; GREY='#7f8aa6'

def data(path):
    ext=os.path.splitext(path)[1][1:].lower()
    with open(os.path.join(ROOT,path),'rb') as f: return f'data:image/{ext};base64,'+base64.b64encode(f.read()).decode()

def esc(t): return html.escape(t,quote=True)

def text(x,y,t,size,fill='#fff',weight=400,family=SANS,anchor='start',extra=''):
    return f'<text x="{x}" y="{y}" font-family="{esc(family)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(t)}</text>'

def frame(body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070d22"/><stop offset="0.6" stop-color="#0d1c45"/><stop offset="1" stop-color="#173a7c"/></linearGradient>
<filter id="shadow" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#000" flood-opacity="0.55"/></filter>
<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{SKY}"/></marker>
<clipPath id="shot"><rect x="0" y="0" width="100%" height="100%" rx="12"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<image href="{data('src/AppBuilder/imagery_logo_white.png')}" x="70" y="62" height="78" width="140" preserveAspectRatio="xMinYMid meet"/>
{text(196,116,'+',44,SOFT,300)}
<image href="{data('docs/design/images/futurebasic_leaf.png')}" x="232" y="56" height="90" width="110" preserveAspectRatio="xMinYMid meet"/>
{body}
<line x1="70" y1="1066" x2="{W-70}" y2="1066" stroke="#ffffff" stroke-opacity="0.12"/>
{text(70,1110,'App Builder for FutureBasic',30,'#fff',700)}
{text(W-70,1110,'Lite edition: free',28,SKY,600,anchor='end')}
{text(70,1150,TAGLINE,21,SOFT,400)}
</svg>
'''

def screenshot(path,x,y,w,pw,ph):
    h=round(w*ph/pw)
    return (f'<g filter="url(#shadow)"><rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" rx="13" fill="#2b3550"/></g>'
            f'<svg x="{x}" y="{y}" width="{w}" height="{h}"><g clip-path="url(#shot)"><image href="{data(path)}" width="{w}" height="{h}" preserveAspectRatio="none"/></g></svg>'),h

def snippet(x,y,w,lines,angle):
    h=26+len(lines)*26
    out=[f'<g transform="rotate({angle} {x+w/2} {y+h/2})" opacity="0.92">',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#0a1128" stroke="{GREY}" stroke-dasharray="7 6" stroke-width="1.5"/>']
    for i,l in enumerate(lines): out.append(text(x+16,y+34+i*26,l,17,'#c8d2ea',400,MONO))
    out.append('</g>')
    return ''.join(out)

def post1():
    b=[text(70,300,"Don't start with",80,'#fff',800),
       text(70,392,'an empty page.',80,'#fff',800),
       text(70,458,'Start with your data. Get the whole app.',36,SKY,500),
       text(70,560,'AI: snippets',24,GREY,700,extra='letter-spacing="2"'),
       snippet(70,590,330,['func loadRows() {','  // TODO: connect','}'],-4),
       snippet(96,712,320,['SELECT * FROM','  Customer;'],3),
       snippet(64,812,340,['<button>Save</button>','// where does this go?'],-2),
       snippet(110,916,280,['let total = 0 // ?'],4)]
    shot,h=screenshot('docs/brief/mac-app.png',520,590,610,2000,1427)
    b+=[f'<path d="M424,780 C452,780 470,780 500,780" stroke="{SKY}" stroke-width="5" fill="none" marker-end="url(#arrow)"/>',
        text(520,560,'App Builder: the whole app',24,SKY,700,extra='letter-spacing="2"'),
        shot]
    return frame(''.join(b))

def post2():
    b=[text(70,300,'Cocoa, without',80,'#fff',800),
       text(70,392,'the climb.',80,'#fff',800),
       text(70,458,'Start from a working app, then make it yours.',36,SKY,500)]
    # the chart: what works, over time
    x0,y0,x1,y1=90,1010,540,560
    b+=[f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{GREY}" stroke-width="2"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{GREY}" stroke-width="2"/>',
        text(x1,y0+34,'time',20,GREY,600,anchor='end'),
        text(x0-14,y1+10,'a working app',20,GREY,600,anchor='end',extra=f'transform="rotate(-90 {x0-24} {y1+10})"')]
    steps=[(x0,y0)]
    sx,sy=x0,y0
    for dx,dy in [(60,0),(0,-18),(50,0),(0,-22),(45,0),(0,-30),(40,0),(0,-60),(35,0),(0,-110),(30,0)]:
        sx+=dx; sy+=dy; steps.append((sx,sy))
    b+=[f'<polyline points="{" ".join(f"{a},{c}" for a,c in steps)}" fill="none" stroke="{GREY}" stroke-width="4" stroke-dasharray="10 8"/>',
        text(sx+16,sy+40,'the usual climb:',20,GREY,700),
        text(sx+16,sy+66,'Swift, Xcode, frameworks',18,GREY,400),
        f'<path d="M{x0},{y0} C{x0+10},{y1+180} {x0+30},{y1+110} {x0+80},{y1+100} S{x1-40},{y1+60} {x1},{y1+40}" fill="none" stroke="{BLUE}" stroke-width="6"/>',
        f'<circle cx="{x0+80}" cy="{y1+100}" r="9" fill="{BLUE}" stroke="#fff" stroke-width="3"/>',
        text(x0+60,y1+150,'App Builder:',22,'#fff',700),
        text(x0+60,y1+178,'a working app on day one',22,SKY,500)]
    # the code: real lines from the generated app's EventHandlers.incl (src/Templates/App)
    cx,cy,cw,ch=610,560,520,400
    code=[('void local fn DoMenu( menuID as long, itemID as long )','#fff'),
          ('if ( fn AppPagesDoMenu( menuID, itemID ) ) then exit fn','#fff'),
          ('// CUSTOMIZE: your own menus here','#7fd18b'),
          ('if ( menuID == 10 && itemID == 1 ) then fn MyReport','#fff'),
          ('end fn','#fff')]
    b+=[f'<g filter="url(#shadow)"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" fill="#0a1128" stroke="#2b3550"/></g>',
        f'<rect x="{cx}" y="{cy}" width="{cw}" height="46" rx="14" fill="#1a2445"/><rect x="{cx}" y="{cy+30}" width="{cw}" height="16" fill="#1a2445"/>',
        ''.join(f'<circle cx="{cx+26+i*22}" cy="{cy+23}" r="7" fill="{c}"/>' for i,c in enumerate(['#ff5f57','#febc2e','#28c840'])),
        text(cx+cw-18,cy+29,'EventHandlers.incl',17,SOFT,600,anchor='end')]
    yy=cy+92
    for line,colour in code:
        # wrap the long lines at a call's comma or a then, as the FB editor would show them in a narrow window
        b.append(text(cx+22,yy,line,14.5,colour,400,MONO)); yy+=42
    b+=[text(cx+24,cy+ch-62,'Readable FutureBasic,',22,'#fff',700),
        text(cx+24,cy+ch-32,"Apple's Cocoa underneath.",22,SKY,500)]
    return frame(''.join(b))

def main():
    os.makedirs(OUT,exist_ok=True)
    for name,svg in (('Post 1 - Empty Page',post1()),('Post 2 - Cocoa Climb',post2())):
        s=os.path.join(OUT,name+'.svg'); p=os.path.join(OUT,name+'.png')
        with open(s,'w') as f: f.write(svg)
        subprocess.run(['node',os.path.join(ROOT,'tools','svg_to_png.js'),s,p],check=True)
        print('wrote',os.path.relpath(p,ROOT))

if __name__=='__main__': main()
