#!/usr/bin/env python3
"""Test: the FutureBasic site builds (tools/make_site.py), and a rebuild keeps what lives only in the site's repository.

    python3 tools/check_site.py

Builds the site twice into a temporary folder:
  1. an empty folder: every page is written; no video is shown (none is there);
  2. a folder that looks like the site's clone - its README.md, .nojekyll, .gitignore and videos/ - built again: those
     are kept (author, 2026-12-06: the video pushed to the site, which a rebuild must not delete), the home page plays
     each video VIDEOS names, near the top, before the free modules, with its title.
Standard library only. Prints PASS / FAIL per check; exits 1 if any failed.
"""
import html
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_site  # noqa: E402

failed = 0


def check(what, ok, detail=''):
    global failed
    print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok or not detail else f'   [{detail}]'))
    if not ok:
        failed += 1


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


with tempfile.TemporaryDirectory() as tmp:
    empty = os.path.join(tmp, 'empty')
    make_site.build(empty)
    home = read(os.path.join(empty, 'index.html'))
    for page in ('index.html', 'styles.css', 'app-builder/index.html', 'sql-generator/index.html', 'logicbank/index.html',
                 'responsive-window/index.html', 'samples/index.html'):
        check(f'an empty folder: {page} written', os.path.isfile(os.path.join(empty, page)))
    check('an empty folder: no video on the home page (none there)', '<video' not in home)
    check('the home page shows App Builder above the free modules, and offers One Design, Three Apps',
          home.index('<h2>App Builder for FutureBasic</h2>') < home.index('<h2>Free modules</h2>')
          and f'href="downloads/{make_site.BROCHURE_NAME}"' in home)
    pro = read(os.path.join(empty, 'app-builder', 'professional.html'))
    check('the Professional page shows its splash first, and the Invoice page',
          pro.index('class="splash" src="LinkedIn-Professional.png"') < pro.index('<h1>') and 'src="MyNW-Invoice-Page.png"' in pro
          and all(os.path.isfile(os.path.join(empty, 'app-builder', f)) for f in ('LinkedIn-Professional.png', 'MyNW-Invoice-Page.png')))
    check('the Professional page offers the two-page PDF (One Design, Three Apps), copied to the downloads',
          f'href="../downloads/{make_site.BROCHURE_NAME}"' in pro and os.path.isfile(os.path.join(empty, 'downloads', make_site.BROCHURE_NAME)))
    check('the Professional page shows the brochure\'s screenshots, the PDF near the top and that licences come soon',
          all(f'src="{f}"' in pro and os.path.isfile(os.path.join(empty, 'app-builder', f)) for f, _ in make_site.PRO_GALLERY)
          and pro.index(f'href="../downloads/{make_site.BROCHURE_NAME}"') < pro.index('<h2>')
          and 'Licences for Professional will be available soon' in pro)
    lite = read(os.path.join(empty, 'app-builder', 'lite.html'))
    check('the Lite page shows its splash first, links Northwind and Professional',
          lite.index('class="splash" src="LinkedIn-Lite.png"') < lite.index('<h1>') and 'examples/northwind/index.html' in lite
          and 'href="professional.html"' in lite and os.path.isfile(os.path.join(empty, 'app-builder', 'LinkedIn-Lite.png')))

    check(f'the Lite page shows the version ({make_site.VERSION}) and what is new in it (docs/RELEASE_NOTES.md)',
          f'Version {make_site.VERSION}</span>' in lite and f'<h2>New in {make_site.VERSION}</h2>' in lite
          and len(make_site.release_news()) > 0 and html.escape(make_site.release_news()[0], quote=False)[:30] in lite)
    pro_version, pro_news = make_site.professional_news()
    check(f'the Professional page shows Professional {pro_version} and what it adds (docs/RELEASE_NOTES.md), still not on sale',
          pro_version == '1.0' and f'<h2>Professional {pro_version}</h2>' in pro and len(pro_news) > 5
          and all(html.escape(t, quote=False)[:30] in pro for t in pro_news) and 'Professional licence: available soon' in pro
          and pro.index(f'<h2>Professional {pro_version}</h2>') < pro.index('<h2>What Professional adds</h2>'))
    check('the App Builder page and the editions page link the Lite page',
          all('href="lite.html"' in read(os.path.join(empty, 'app-builder', f)) for f in ('index.html', 'editions.html')))
    check('the App Builder page and the editions page link the Professional page',
          all('href="professional.html"' in read(os.path.join(empty, 'app-builder', f)) for f in ('index.html', 'editions.html')))

    clone = os.path.join(tmp, 'imagery-fb-site')
    os.makedirs(os.path.join(clone, 'videos'))
    kept = {'README.md': '# the site\n', '.nojekyll': '', '.gitignore': '.DS_Store\n'}
    for name, text in kept.items():
        with open(os.path.join(clone, name), 'w') as f:
            f.write(text)
    name, title, line = make_site.VIDEOS[0]
    with open(os.path.join(clone, 'videos', name), 'wb') as f:
        f.write(b'\0' * 1024)
    # a Lite release DMG already on the site, and a TEST one beside it (never published)
    os.makedirs(os.path.join(clone, 'downloads'))
    lite_dmg = 'App-Builder-for-FutureBasic-Lite-1.0-2026-12-07.dmg'
    for dmg in (lite_dmg, 'App-Builder-for-FutureBasic-Lite-1.0-2026-12-07-TEST.dmg'):
        with open(os.path.join(clone, 'downloads', dmg), 'wb') as f:
            f.write(b'\0' * 2048)
    with open(os.path.join(clone, 'stale.html'), 'w') as f:
        f.write('old')
    # the DMG the build publishes: a release DMG in dist/ (on the Mac, after tools/make_dmg.sh) wins over the site's own,
    # so the checks below expect whichever one the build chooses, not always the one planted here
    lite_chosen = os.path.basename(make_site.example_dmgs(os.path.abspath(clone))[make_site.LITE_DMG])
    lite_planted = lite_chosen == lite_dmg
    lite_dmg = lite_chosen
    make_site.build(clone)
    for kept_name, text in kept.items():
        path = os.path.join(clone, kept_name)
        check(f'a rebuild keeps {kept_name}', os.path.isfile(path) and read(path) == text)
    check('a rebuild keeps the video', os.path.getsize(os.path.join(clone, 'videos', name)) == 1024)
    check('a rebuild removes what it no longer makes', not os.path.exists(os.path.join(clone, 'stale.html')))
    home = read(os.path.join(clone, 'index.html'))
    src = 'videos/' + name
    check('the home page plays the video, with its controls', f'<video controls preload="metadata" playsinline src="{src}">' in home)
    check('the home page: the video\'s title and line', f'<h2>{make_site.esc(title)}</h2>' in home and make_site.esc(line) in home)
    check('the home page: the video before the free modules', 0 < home.index('<video') < home.index('<h2>Free modules</h2>'))
    check('the home page: a link to the file where video does not play', f'<a href="{src}">' in home)

    lite_on = f'<a class="button" href="../downloads/{lite_dmg}">Download Lite (free'
    pages = {f: read(os.path.join(clone, 'app-builder', f)) for f in ('index.html', 'lite.html', 'editions.html', 'professional.html')}
    check('with a Lite DMG: the Lite button downloads it, on every App Builder page',
          all(lite_on in html_ and 'Lite: Coming Soon' not in html_ for html_ in pages.values())
          and (not lite_planted or os.path.getsize(os.path.join(clone, 'downloads', lite_dmg)) == 2048))
    check('with a Lite DMG: the Professional licence is still to come', all('Professional licence: available soon' in h for h in pages.values()))
    check('a TEST DMG is never published', not any('TEST' in f for f in os.listdir(os.path.join(clone, 'downloads'))))
    check('with a Lite DMG: the home page card downloads it', f'href="downloads/{lite_dmg}"' in home)
    if not os.path.isdir(os.path.join(make_site.ROOT, 'dist')):
        check('without a Lite DMG: Lite is Coming Soon', 'Lite: Coming Soon' in read(os.path.join(empty, 'app-builder', 'lite.html')))

# FutureBasic's build output on the Mac never goes into a download (its translated runtime is FB-team code)
with tempfile.TemporaryDirectory() as tmp:
    example = os.path.join(tmp, 'Example')
    for rel in ('Example.fb', 'build_temp_Example/ArmDir/_0_TranslatedRuntime.a', 'Example.app/Contents/MacOS/Example',
                'Data/nginx.pid'):
        os.makedirs(os.path.dirname(os.path.join(example, rel)), exist_ok=True)
        with open(os.path.join(example, rel), 'w') as f:
            f.write('x')
    zip_path = os.path.join(tmp, 'Example.zip')
    make_site.zip_folder(example, zip_path, 'Example')
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
    check('a download leaves out FB\'s build output (build_temp_*, the built .app, nginx.pid)', names == ['Example/Example.fb'])

print('check_site:', failed, 'failed')
sys.exit(1 if failed else 0)
