#!/usr/bin/env python3
"""
check_web_app - test only: the web app Generate Web App writes, linted with the runtime (docs/features/WEB_APP_FEATURE.md).

    check_web_app.py [<path to FutureBasic_Documentation>]
    check_web_app.py --help

The generator (src/AppBuilder/Web Generator.incl) writes Pages.incl and the project's data.fbproj as text. FB does not
run here, so this check plays that string building from the generator's source (WebGenPagesSource, WebGenProjectFile:
each MutableStringAppendString, StringWithFormat, if and for), for a Lite app and a Professional one. Each is put in a
temporary project with the files the generator copies - the runtime it lists (src/Runtime), the starting files
(src/Templates/Web, Rules.incl) - and Web Pages.json from the reference (tools/web_app_reference.py), then fblint runs
on it: a call to a function that does not exist, a function called before it is defined in the build order, a keyword
used as a name fail here instead of in the author's build. It also checks that the generator and the runtime agree with
the reference on Web Pages.json's keys, and that the runtime's copies of the Web Toolkit are the toolkit's.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
    print(__doc__); sys.exit(0)
DOCS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', 'FutureBasic_Documentation')
if not os.path.isdir(DOCS):
    DOCS = os.path.join(ROOT, '..', 'futurebasic_documentation')
sys.path.insert(0, HERE)
import web_app_reference as war                                    # noqa: E402
import pages_reference as pr                                       # noqa: E402
from sqlite_model import read_model                                # noqa: E402

failed = 0


def check(what, ok, detail=''):
    global failed
    print(('PASS  ' if ok else 'FAIL  ') + what + ('' if ok else f'   [{detail}]'))
    if not ok:
        failed += 1


def read(path):
    return open(path, newline='').read().replace('\r', '\n')


gen = read(os.path.join(ROOT, 'src', 'AppBuilder', 'Web Generator.incl'))
pages_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'Web App Pages.incl'))


def fn_body(name):
    start = gen.index('local fn ' + name)
    end = gen.index('\nend fn', start)
    return gen[start:end].split('\n')[1:]


def fn_array(name):
    """the array literals a generator function returns (exit fn = @[...] and end fn = @[...]), in order"""
    start = gen.index('local fn ' + name)
    end = gen.index('\n\n', gen.index('\nend fn', start))
    return [re.findall(r'@"([^"]*)"', a) for a in re.findall(r'@\[([^\]]*)\]', gen[start:end])]


pro_files, lite_files = fn_array('WebGenDataFiles')
toolkit = fn_array('WebGenToolkitFiles')[0]


def data_files(edition):
    return pro_files if edition == 'professional' else lite_files


def data_layer(edition):
    return 'Web Data Professional.incl' if edition == 'professional' else 'Web Data Lite.incl'


def runtime_files(edition):
    body = re.search(r'local fn WebGenRuntimeFiles\(.*?\nend fn = files', gen, re.S).group(0)
    tail = re.search(r'MutableArrayAddObjectsFromArray\( files, @\[ ([^\]]*) \] \)\n', body).group(1)
    pro = re.search(r'EDITION_PROFESSIONAL \) \) then MutableArrayAddObjectsFromArray\( files, @\[ ([^\]]*) \] \)', body).group(1)
    return (data_files(edition) + toolkit + [data_layer(edition)] + re.findall(r'@"([^"]*)"', tail)
            + (re.findall(r'@"([^"]*)"', pro) if edition == 'professional' else []))


# --- playing the generator's string building ---

def unescape(t):
    return t.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')


def split_args(t):
    out, depth, cur, i = [], 0, '', 0
    while i < len(t):
        c = t[i]
        if c == '"':
            j = i + 1
            while t[j] != '"':
                j += 2 if t[j] == '\\' else 1
            cur += t[i:j + 1]; i = j + 1; continue
        if c in '([': depth += 1
        if c in ')]': depth -= 1
        if c == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += c
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out


def ev(e, env):
    e = e.strip()
    if e.startswith('@"'):
        return unescape(e[2:-1])
    m = re.match(r'fn (\w+)\((.*)\)$', e)
    if m:
        name, args = m.group(1), split_args(m.group(2))
        if name == 'StringWithFormat':
            fmt, vals = ev(args[0], env), [ev(a, env) for a in args[1:]]
            out = ''
            for part in re.split(r'(%@|%%)', fmt):
                out += (str(vals.pop(0)) if part == '%@' else '%' if part == '%%' else part)
            return out
        if name == 'WebGenShellQuote':
            return "'" + ev(args[0], env).replace("'", "'\\''") + "'"
        if name == 'AppQuote':
            return ev(args[0], env).replace('\\', '\\\\').replace('"', '\\"')
        if name == 'WebGenDataLayer':
            return data_layer(env['edition'])
        if name == 'WebGenDataFiles':
            return data_files(env['edition'])
        if name == 'WebGenToolkitFiles':
            return toolkit
        raise ValueError('unknown fn ' + name)
    if e in env:
        return env[e]
    raise ValueError('unknown expression ' + e)


def cond(c, env):
    c = c.strip()
    table = {'fn StringIsEqual( edition, EDITION_PROFESSIONAL )': env['edition'] == 'professional',
             'fn EditionRulesInApp( edition )': env['edition'] == 'lite',
             'securityOn': env.get('securityOn', False)}
    if c not in table:
        raise ValueError('unknown condition ' + c)
    return table[c]


def stmt(line, env, out):
    m = re.match(r'MutableStringAppendString\( s, (.*) \)$', line)
    if m:
        out.append(ev(m.group(1), env)); return
    m = re.match(r'(\w+) = (.*)$', line)
    if m:
        env[m.group(1)] = ev(m.group(2), env); return
    raise ValueError('unknown statement ' + line)


def run(lines, env, out):
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith('//') or re.match(r'^(CF\w+|BOOL|long)\s', line):
            m = re.match(r'^CF\w+\s+(\w+)\s*=\s*(@".*")$', line)
            if m:
                env[m.group(1)] = ev(m.group(2), env)
            i += 1; continue
        m = re.match(r'if \((.*)\) then (.*)$', line)
        if m:
            if cond(m.group(1), env):
                stmt(m.group(2), env, out)
            i += 1; continue
        m = re.match(r'if \((.*)\)$', line)
        if m:
            depth, j, els = 1, i + 1, None
            while depth:
                t = lines[j].strip()
                if re.match(r'if \(.*\)$', t): depth += 1
                elif t == 'end if': depth -= 1
                elif t == 'else' and depth == 1: els = j
                j += 1
            end = j - 1
            body = lines[i + 1:els] if els else lines[i + 1:end]
            other = lines[els + 1:end] if els else []
            run(body if cond(m.group(1), env) else other, env, out)
            i = end + 1; continue
        m = re.match(r'for (\w+) in (\w+)$', line)
        if m:
            j = i + 1
            while lines[j].strip() != 'next':
                j += 1
            for v in env[m.group(2)]:
                env[m.group(1)] = v
                run(lines[i + 1:j], env, out)
            i = j + 1; continue
        stmt(line, env, out)
        i += 1


def play(name, env):
    out = []
    run(fn_body(name), dict(env), out)
    return ''.join(out)


def project_env(edition):
    return {'edition': edition, 'dataFiles': data_files(edition), 'toolkitFiles': toolkit}


# --- the checks ---

# every file the generator copies exists where the Studio installs it from
for edition in ('lite', 'professional'):
    missing = [f for f in runtime_files(edition) if not os.path.exists(os.path.join(ROOT, 'src', 'Runtime', f))]
    check(f'{edition}: every runtime file the generator copies is in src/Runtime', not missing, missing)
templates = re.search(r'CFArrayRef\s+templates = @\[ ([^\]]*) \]', gen).group(1)
templates = re.findall(r'@"([^"]*)"', templates)
templates += re.findall(r'AppCopyTemplateFile\( @"Web", @"([^"]+)", folderURL \)', gen)   # copied on every generation
missing = [f for f in templates if not os.path.exists(os.path.join(ROOT, 'src', 'Templates', 'Web', f))]
check('every starting file is in src/Templates/Web', not missing, missing)
# the Info.plist names the executable FB builds, <project>.app/Contents/MacOS/<project> (author's Build Log, 2026-12-11:
# built, then "Could not launch "MyNW.app"": the template named it WebApp): the template for its own project (Web
# App.fbeproj), the generated app's set to the project's name on every generation, after the templates are copied
import plistlib
tpl = plistlib.load(open(os.path.join(ROOT, 'src', 'WebToolkit', 'Template', 'Info.plist'), 'rb'))
launchd = plistlib.load(open(os.path.join(ROOT, 'src', 'WebToolkit', 'Template', 'com.example.webapp.plist'), 'rb'))
check('the template\'s Info.plist and LaunchAgent name the executable its project builds (Web App)',
      os.path.isdir(os.path.join(ROOT, 'src', 'WebToolkit', 'Template', 'Web App.fbeproj')) and tpl['CFBundleExecutable'] == 'Web App'
      and '/Web App.app/Contents/MacOS/Web App' in ' '.join(launchd.get('ProgramArguments', [launchd.get('Program', '')])), (tpl['CFBundleExecutable'], launchd))
name_fn = '\n'.join( fn_body('WebGenNameInfoPlist') )
loop_at = gen.index('for fileName in templates\nif ( fn AppCopyTemplateFile( @"Web", fileName, folderURL ) == NO ) then ok = NO\nnext\n')
# the API Logic Server stopped (author, 2026-12-11: "we need to not crash, if the ALS is not running"): the request's
# answer released once (no ARC in FB: the old CFAutorelease of an autoreleased dictionary crashed at the pool's drain),
# and the page says the server did not answer instead of showing an empty list
pro = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Data Professional.incl'))
lite = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Data Lite.incl'))
sync = pro[pro.index('CFDictionaryRef WebDataSyncRequest( CFStringRef method, CFStringRef urlText, CFDataRef body, CFStringRef token, CFStringRef contentType )\n{'):]
sync = sync[:sync.index('\nEndC')]
check('the request without ARC: no CFAutorelease or __bridge_retained; the handler keeps data and error (CFBridgingRetain), released once',
      'CFAutorelease' not in sync and '__bridge_retained' not in sync and sync.count('CFBridgingRetain(') == 2 and sync.count('CFRelease(') == 2)
check('no answer from the server: WebDataServerProblem in both data layers, said on the part\'s band after its records are read',
      'local fn WebDataServerProblem as CFStringRef' in pro and 'local fn WebDataServerProblem as CFStringRef' in lite
      and 'if ( status == 0 )' in pro and pages_rt.count('fn WebAppSayServerProblem( session, pageIndex,') == 2)
# a table keeps its column list under "columns", a form in columns its count: only a container's is read as a number
# (author's crash report, 2026-12-11: "-[__NSArrayM intValue]" in WebCommonAttributes, on every page with a table)
render = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Render.incl'))
common = render[render.index('local fn WebCommonAttributes'):]
common = common[:common.index('\nend fn')]
columns_lines = [l for l in common.split('\n') if '@"columns"' in l and 'NumberLongValue' in l]
check('a table\'s column list is never read as a form\'s column count (WebCommonAttributes: containers only)',
      len(columns_lines) == 1 and '@"kind" ), @"container" )' in columns_lines[0])
# the Form laid out as the desktop's (author, 2026-12-11: "not just single column form elements, but 2 column and 3
# column as well"): Model.json carries formColumns, the toolkit's WebSetFormColumns, web.css lays the columns out
xib = read(os.path.join(ROOT, 'src', 'AppBuilder', 'XIB Generator.incl'))
css = read(os.path.join(ROOT, 'src', 'WebToolkit', 'Resources', 'web.css'))
check('Form columns: Model.json formColumns, WebAppFormColumns as web_app_reference.form_columns, the toolkit and web.css',
      '@"formColumns" )' in xib and 'fn WebSetFormColumns( session, formId, fn WebAppFormColumns( entity, fn ArrayCount( fields ) ), labelChars )' in pages_rt
      and 'if ( fieldCount <= 24 ) then columns = 2' in pages_rt and 'if ( fieldCount <= 10 ) then columns = 1' in pages_rt
      and 'data-fb-columns' in read(os.path.join(ROOT, 'src', 'WebToolkit', 'Web Render.incl'))
      and '.fb-form[data-fb-columns="3"] { column-count: 3;' in css and '.fb-form[data-fb-columns], .fb-form[data-fb-columns="3"] { column-count: 1; }' in css)
check('a Form\'s drop-downs of parent records read again when the page loads, until they have records (signed in)',
      'fn WebAppFillLookups( session, pageIndex )' in pages_rt and '@"lookupsFilled"' in pages_rt)
check('the generated app\'s Info.plist: CFBundleExecutable and CFBundleName set to the project\'s name, after the templates are copied, as XML',
      'MutableDictionarySetObjectForKey( info, projectLabel, @"CFBundleExecutable" )' in name_fn and 'MutableDictionarySetObjectForKey( info, projectLabel, @"CFBundleName" )' in name_fn
      and 'NSPropertyListXMLFormat_v1_0' in name_fn and gen.index('fn WebGenNameInfoPlist( projectLabel, folderURL )', loop_at) > loop_at)
same = [f for f in toolkit + ['Web Binding.incl'] if open(os.path.join(ROOT, 'src', 'Runtime', f), 'rb').read() != open(os.path.join(ROOT, 'src', 'WebToolkit', f), 'rb').read()]
same += [f for f in ('web.js', 'web.css') if open(os.path.join(ROOT, 'src', 'Runtime', f), 'rb').read() != open(os.path.join(ROOT, 'src', 'WebToolkit', 'Resources', f), 'rb').read()]
same += [f for f in templates if f != 'EventHandlers.incl' and open(os.path.join(ROOT, 'src', 'Templates', 'Web', f), 'rb').read() != open(os.path.join(ROOT, 'src', 'WebToolkit', 'Template', f), 'rb').read()]
check('the runtime\'s and the templates\' copies of the Web Toolkit are the toolkit\'s', not same, same)

# Web Pages.json: the generator writes the reference's keys, the runtime reads them
copied = re.findall(r'@"(\w+)"', re.search(r'CFArrayRef\s+copied = @\[([^\]]*)\]', gen).group(1))
check('the generator writes a part\'s keys as the reference (and follows, editable)', set(copied) | {'follows', 'editable'} == set(war.PART_KEYS), copied)
check('the generator writes what of a part is edited ("edit": form, grid or null; an extension of the driver its Form)',
      '@"edit"' in gen and 'PagePartEditMode' in gen and 'PagePartExtendsDriver' in gen and '@"edit" : @"form"' in gen)
for key in ('"edit"', '"entity"', '"display"', '"attributes"', '"follows"', '"editable"', '"header"', '"footer"', '"texts"', '"how"', '"fks"', '"parentKeys"', '"style"', '"at"'):
    check(f'the runtime reads {key}', '@' + key in pages_rt)
check('the follows the reference keeps (children, parent, same) are the generator\'s',
      all(f'@"{h}"' in gen[gen.index('local fn WebGenPart'):gen.index('local fn WebGenPage(')] for h in war.WEB_HOWS))

# paging and edited grids (PD-5 on the web): the page's one Save through the edition's data layer
def fb_fn_void(text, name):
    i = text.index('void local fn ' + name + '(')
    j = text.find('\nend fn', i)
    return text[i:j]


def fb_fn(text, name):
    i = text.index('local fn ' + name + '(')
    j = text.find('\nend fn', i)
    return text[i:j]


lite_rt = open(os.path.join(ROOT, 'src', 'Runtime', 'Web Data Lite.incl'), newline='').read().replace('\r', '\n')
pro_rt = open(os.path.join(ROOT, 'src', 'Runtime', 'Web Data Professional.incl'), newline='').read().replace('\r', '\n')
lite_save = fb_fn(lite_rt, 'WebDataSaveAll')
pro_save = fb_fn(pro_rt, 'WebDataSaveAll')
check('Lite: the page\'s Save through LogicBank for FutureBasic, in one transaction (DataBegin ... LogicFinish)',
      all(x in lite_save for x in ('fn DataBegin', 'fn LogicInsert', 'fn LogicUpdate', 'fn LogicDelete', 'fn LogicFinish( ok )', 'PageEditsResolved')))
check('Professional: the page\'s Save to the API Logic Server (save-all, else one JSON:API request at a time)',
      all(x in pro_save for x in ('/api/imagery/save-all', 'fn LogicInsert', 'fn LogicUpdate', 'fn LogicDelete', 'checksum', 'PageEditsResolved')))
page_save = fb_fn(pages_rt, 'WebAppPageSave')
check('the page\'s Save: the operations (Page Edits.incl) to WebDataSaveAll, refused: the edits kept',
      'PageEditsOperations( header, partsEdits, forms )' in page_save and 'fn WebDataSaveAll( operations )' in page_save
      and page_save.index('exit fn', page_save.index('message != NULL')) < page_save.index('WebAppRefreshPage'))
check('a page with an edited grid, or more than one Form, saves as one', 'fn WebAppPageSavesAsOne( pageIndex )' in fb_fn(pages_rt, 'WebAppSave')
      and 'fn WebAppPageHasGrids( pageIndex )' in fb_fn(pages_rt, 'WebAppPageSavesAsOne'))
check('one set of New / Save / Delete on a page: only the first edited Form builds them, in its card\'s title row on the right (author, 2026-12-11)',
      'partIndex != fn WebAppButtonPart( pageIndex )' in pages_rt
      and 'fn WebContainer( session, fn WebAppId( pageIndex, partIndex, @"title" ), fn WebAppId( pageIndex, partIndex, @"buttons" ), @"cardactions" )' in pages_rt and 'fn WebAppPartIsForm( pageIndex, k ) ) then exit fn = k' in fb_fn(pages_rt, 'WebAppButtonPart'))
check('an edited grid: cells, Add Row, Delete Row', all(x in pages_rt for x in ('@"edited", @fn WebAppCellEdited', '@fn WebAppAddRow', '@fn WebAppDeleteRow')))
check('every List: the pager and Max rows', all(x in pages_rt for x in ('@fn WebAppPagerClicked', '@"entered", @fn WebAppMaxRowsEntered', 'fn WebAppBuildPager( session, pageIndex, partIndex, cardId )')))
# links between pages on the web, as the desktop's PD-1 / PD-1b (author, 2026-12-11: "user can not navigate to Product
# from the Invoice Line. Navigation from page to Page should be a left hand navigation, not buttons along the top. The
# Product page navigation should not be visible when the link is associated with detail row item")
render_rt = open(os.path.join(ROOT, 'src', 'Runtime', 'Web Render.incl'), newline='').read().replace('\r', '\n')
js_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'web.js'))
css_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'web.css'))
check('the generator writes a page\'s "inNav" (AppPageInNavigation) and "links" (WebGenLinks, PageLinkRowColumn); page 0 when none is',
      '@"inNav"' in gen and '@"links"' in gen and 'fn AppPageInNavigation( pageList, i )' in gen and 'local fn WebGenLinks(' in gen
      and 'PageLinkRowColumn' in gen)
check('a link carries the reference\'s keys', all(f'@"{k}"' in gen[gen.index('local fn WebGenLinks('):] for k in ('fromPart', 'page', 'title', 'how', 'fks', 'parentKeys', 'column')))
build = fb_fn(pages_rt, 'WebAppBuild') if 'local fn WebAppBuild(' in pages_rt else pages_rt[pages_rt.index('void local fn WebAppBuild( session as WebSessionRef, appTitle'):]
check('the navigation down the left (a shell: sidebar and main), a button only for a page in the navigation',
      '@"app", @"shell" )' in build and '@"nav", @"sidebar" )' in build and '@"main", @"column" )' in build
      and 'if ( fn WebAppPageInNav( i ) == NO ) then continue' in build and '.fb-shell {' in css_rt and '.fb-sidebar {' in css_rt)
check('a part with links: an Open <Page> button on its card for a link with no button in its rows (WebAppLinkOnCard as '
      'web_app_reference card_links: "the Open Product button ... it\'s redundant"), its table listening for "linked"',
      'fn WebAppBuildLinks( session, pageIndex, partIndex, cardId )' in pages_rt and '@"linked", @fn WebAppRowLinked' in pages_rt
      and '@"Open %@"' in pages_rt and '@fn WebAppOpenClicked' in pages_rt
      and 'if ( fn WebAppLinkOnCard( pageIndex, partIndex, link ) == NO ) then continue' in fb_fn_void(pages_rt, 'WebAppBuildLinks')
      and all(x in pages_rt[pages_rt.index('local fn WebAppLinkOnCard('):] for x in ('fn WebAppPartHasTable( pageIndex, partIndex ) == NO', '@"attributes"', 'fn ArrayContainsObject(')))
part_fn = fb_fn_void(pages_rt, 'WebAppBuildPart')
icon_fn = pages_rt[pages_rt.index('local fn WebAppIcon('):]
icon_fn = icon_fn[:icon_fn.index('\nend fn')]
check('a card\'s title row: icon and heading left, an edited grid\'s Add Row / Delete Row right, above the grid '
      '("these should be above the grid, and float right")',
      '@"cardtitle" )' in part_fn and '@"cardactions" )' in part_fn
      and part_fn.index('@"cardactions" )') < part_fn.index('fn WebTable(') and part_fn.index('@"Add Row"') < part_fn.index('fn WebTable(')
      and '.fb-cardactions { margin-left: auto;' in css_rt)
check('recommended icons on the page\'s and the cards\' titles, as web_app_reference.recommended_icon, each drawn in web.css',
      all(f'@"{icon}"' in icon_fn and f'.fb-icon-{icon} {{ --fb-icon:' in css_rt for icon, _ in war.ICON_WORDS)
      and all(f'@"{w}"' in icon_fn for _, words in war.ICON_WORDS for w in words)
      and '@"form"' in icon_fn and '.fb-icon-form {' in css_rt and '.fb-icon-list {' in css_rt
      and 'fn WebAppIcon( entity, fn WebAppPartDisplay( pageIndex, partIndex ) )' in part_fn
      and 'fn WebAppIcon( fn WebAppPartEntity( pageIndex, 0 ), fn WebAppPartDisplay( pageIndex, 0 ) )' in fb_fn_void(pages_rt, 'WebAppBuildPage'))
check('the navigation stays in view while the page scrolls (sticky, its own height; the shell paints the blue column)',
      'overflow-y: auto; padding: 16px 10px;' in css_rt and 'background: linear-gradient(to right, var(--fb-nav-bg) var(--fb-nav-width)' in css_rt)
check('a row\'s link: the column of the link\'s foreign key gets "link"; the toolkit draws its button, web.js sends "linked"',
      '@"link" )' in pages_rt and 'local fn WebColumnLink(' in render_rt and 'data-fb-link' in render_rt
      and "closest('[data-fb-link]')" in js_rt and "'linked'" in js_rt and '.fb-cell-link {' in css_rt)
open_fn = pages_rt[pages_rt.index('void local fn WebAppOpenLink('):]
open_fn = open_fn[:open_fn.index('\nend fn')]
check('a link followed: "Choose a row first" with no record; the trail pushed, the page filtered, shown',
      '"Choose a row first: the page opens on it."' in open_fn and 'MutableArrayAddObject( fn WebAppTrail( session )' in open_fn
      and '@"linkFilter" )' in open_fn and 'fn WebAppShowPage( session, target )' in open_fn)
build_page = pages_rt[pages_rt.index('void local fn WebAppBuildPage('):]
build_page = build_page[:build_page.index('\nend fn')]
check('Back - a left arrow, its tool tip Back - in the page\'s title row, first, then the icon and the title (author, 2026-12-11)',
      build_page.index('@"titled" ), @"titled" )') < build_page.index('@"back" ), fn StringWithFormat( @"%C", 0x2190 )') < build_page.index('icon-%@') < build_page.index('fn WebHeading(')
      and 'fn WebSetToolTip( session, fn WebAppPageId( pageIndex, @"back" ), @"Back" )' in build_page
      and '.fb-titled > [class*="fb-icon-"] {' in css_rt and '.fb-titled > .btn { flex: 0 0 auto; }' in css_rt)
back_fn = pages_rt[pages_rt.index('void local fn WebAppBackClicked('):]
back_fn = back_fn[:back_fn.index('\nend fn')]
check('Back: the trail popped, the page shown as it was left (not read again)',
      'MutableArrayRemoveLastObject( trail )' in back_fn and 'WebAppShowSection' in back_fn and 'WebAppLoadPage' not in back_fn)
def fb_fn_typed(source, name):
    """a typed fn, to the end of its last line (end fn = value)"""
    body = source[source.index(f'local fn {name}('):]
    end = body.index('\nend fn')
    return body[:body.index('\n', end + 1) if '\n' in body[end + 1:] else len(body)]


part_records = fb_fn_typed(pages_rt, 'WebAppPartRecords')
check('the driver of a page opened by a link reads the link\'s records (WebAppPageFilter, or the link through a join table)',
      'if ( partIndex == 0 ) then exit fn = fn WebAppPageFilter( session, pageIndex )' in pages_rt
      and '@"linkThrough" )' in part_records and 'fn DataFetch( entity, filter, NULL )' in part_records)
check('every List and every Detail of a set reads its records in one place (WebAppPartRecords)',
      'CFArrayRef        records = fn WebAppPartRecords( session, pageIndex, partIndex )' in fb_fn_void(pages_rt, 'WebAppFillTable')
      and 'CFArrayRef        records = fn WebAppPartRecords( session, pageIndex, partIndex )' in fb_fn_void(pages_rt, 'WebAppNavRead'))
through_fn = fb_fn_typed(pages_rt, 'WebAppThroughRecords')
check('many to many: a part or a page through a join table - its rows for the source, then each target, once each (web_app_reference link_rows)',
      'fn DataFetch( (CFStringRef)table, filter, NULL )' in through_fn and 'fn DataFetchOne( targetEntity, filter )' in through_fn
      and 'fn WebSameValues( other, keyValues )' in through_fn
      and 'WebAppThroughRecords( fn DictionaryObjectForKey( follows, @"through" ), source, entity )' in part_records
      and 'if ( fn StringIsEqual( how, @"through" ) ) then exit fn = @{}' in pages_rt)
open_fn2 = fb_fn_void(pages_rt, 'WebAppOpenLink')
check('a link through a join table opens its page on the source record (kept, so a save reads the set again); a page in the navigation forgets it',
      '@{ @"through" : fn DictionaryObjectForKey( link, @"through" ), @"source" : source }' in open_fn2
      and '@"linkThrough" ) )' in fb_fn_void(pages_rt, 'WebAppNavClicked'))
check('the generator writes a link\'s and a part\'s join table, and the navigator of a Detail of a set (Page Parts.incl PagePartNavigates)',
      '@"through" : through' in gen and '@"through" )   // the join table and its keys' in gen
      and 'fn PagePartNavigates( part, index ) ), @"navigator" )' in gen
      and 'StringIsEqual( (CFStringRef)how, @"through" )' in open(os.path.join(ROOT, 'src/AppBuilder/Page Parts.incl'), newline='').read().replace('\r', '\n'))
check('a parent link from a record with an empty key says why nothing opens; an employee with no manager is at the top, the leader'
      ' (author: "When a Person (Employee) has no manager, he is the Leader (CEO) maybe"; pages_reference empty_key_message)',
      '- it is at the top (the leader).' in fb_fn_typed(pages_rt, 'WebAppEmptyKeyMessage')
      and 'emptyKey = fn WebAppEmptyKeyMessage( link, source, fn StringIsEqual( fn WebAppPartEntity( pageIndex, partIndex ), fn WebAppPartEntity( target, 0 ) ) )' in open_fn2)
check('a Detail of a set has the record navigator (author: "navigation over record set of target entity list"): its own records, place and buttons',
      '@"navigator" )' in fb_fn_typed(pages_rt, 'WebAppPartHasNavigator')
      and 'fn WebAppNavRead( session, pageIndex, partIndex )' in fb_fn_void(pages_rt, 'WebAppLoadPart')
      and 'long partIndex = fn WebAppIdNumber( widgetId, 1 )' in fb_fn_void(pages_rt, 'WebAppNavigate')
      and 'fn WebAppLoadFollowers( session, pageIndex, partIndex )' in fb_fn_void(pages_rt, 'WebAppNavigate')
      and 'if ( fn WebAppPartHasNavigator( pageIndex, k ) )' in fb_fn_void(pages_rt, 'WebAppRefreshPage'))
check('a page in the navigation drops its link\'s filter and the trail', all(x in fb_fn_void(pages_rt, 'WebAppNavClicked') for x in ('MutableArrayRemoveAllObjects( fn WebAppTrail( session ) )', '@"linkFilter" ) )')))
copies = [os.path.join('src', d, f) for d in ('WebToolkit', 'WebToolkit/Template', 'WebToolkitExample') for f in ('Web Render.incl', 'Web Widgets.incl')]
copies += [os.path.join('src', d, f) for d in ('WebToolkit/Resources', 'WebToolkit/Template', 'WebToolkitExample') for f in ('web.js', 'web.css')]
differ = [c for c in copies if open(os.path.join(ROOT, c), 'rb').read() != open(os.path.join(ROOT, 'src', 'Runtime', os.path.basename(c)), 'rb').read()]
check('every copy of Web Render.incl, Web Widgets.incl, web.js and web.css is the runtime\'s', not differ, differ)
ev_copies = [os.path.join('src', d, 'Web Events.incl') for d in ('WebToolkit', 'WebToolkit/Template', 'WebToolkitExample')]
ev_copies += [os.path.join('src', 'WebToolkit', 'Resources', f) for f in ('leaflet.js', 'leaflet.css', 'Leaflet LICENSE.txt')]
differ = [c for c in ev_copies if open(os.path.join(ROOT, c), 'rb').read() != open(os.path.join(ROOT, 'src', 'Runtime', os.path.basename(c)), 'rb').read()]
check('every copy of Web Events.incl and Leaflet\'s files is the runtime\'s', not differ, differ)
widgets_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Widgets.incl'))
render_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Render.incl'))
events_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Events.incl'))
check('the map (author, 2026-12-11: "web app, add the map with Leaflet and OpenStreetMap"): WebMap, its points and choice, drawn as .fb-map with its points as JSON',
      all(x in widgets_rt for x in ('local fn WebMap(', 'void local fn WebSetMapPoints(', 'void local fn WebSetMapSelected('))
      and '@"list", @"map" ]' in render_rt and 'case 17 // map' in render_rt and 'data-fb-map=' in render_rt)
check('...the app answers fbweb/leaflet.js and leaflet.css from its Resources (none there: 404); another tile provider: WebUseMapTiles',
      'fbweb/leaflet.js' in events_rt and 'fbweb/leaflet.css' in events_rt and 'void local fn WebUseMapTiles(' in events_rt
      and "img-src 'self' data: https:" in events_rt)
check('...web.js loads Leaflet once, draws pins as text labels, sends "selected" with the row, keeps the map on a redraw, waits for a page shown',
      all(x in js_rt for x in ("base + 'fbweb/leaflet.js'", 'textContent = p.title', "send(el.getAttribute('data-fb-id'), 'selected', row)",
                                "if (w.classList.contains('fb-map')) { mapRedraw(", 'new ResizeObserver', 'https://tile.openstreetmap.org/',
                                'OpenStreetMap</a> contributors', "referrerPolicy: 'strict-origin-when-cross-origin'")))
check('...the generator keeps a Map (no longer a List); the web app draws the map alone, its List and pager hidden (author, 2026-12-11: a Map and a Detail, "linked 1 to 1"): pins from every row, a pin chooses its row, a row its pin',
      '@"map" ) ) then MutableDictionarySetObjectForKey( out, @"list"' not in gen
      and '@"map" )' in fb_fn_typed(pages_rt, 'WebAppPartHasTable')
      and 'fn WebMap( session, cardId, fn WebAppId( pageIndex, partIndex, @"map" ) )' in fb_fn_void(pages_rt, 'WebAppBuildPart')
      and 'fn WebSetVisible( session, fn WebAppId( pageIndex, partIndex, @"table" ), NO )' in fb_fn_void(pages_rt, 'WebAppBuildPart')
      and 'fn WebSetVisible( session, fn WebAppId( pageIndex, partIndex, @"pager" ), NO )' in fb_fn_void(pages_rt, 'WebAppBuildPart')
      and 'fn WebSetMapPoints(' in fb_fn_void(pages_rt, 'WebAppShowRows')
      and 'fn WebSetMapSelected(' in fb_fn_void(pages_rt, 'WebAppRowSelected')
      and 'fn WebAppShowRows( session, pageIndex, partIndex, fn WebAppPageOfChosen( session, pageIndex, partIndex ) )' in fb_fn_void(pages_rt, 'WebAppMapClicked'))
check('the toolkit: an edited column\'s cells, the "edited" event read', 'data-fb-cell' in open(os.path.join(ROOT, 'src', 'Runtime', 'Web Render.incl'), newline='').read()
      and 'local fn WebCellEdit(' in open(os.path.join(ROOT, 'src', 'Runtime', 'Web Widgets.incl'), newline='').read().replace('\r', '\n'))

# Pages.incl, as the generator writes it
lite_pages = play('WebGenPagesSource', {'title': 'Northwind "Traders"', 'edition': 'lite', 'hostURL': 'http://localhost:5656', 'securityOn': False})
pro_pages = play('WebGenPagesSource', {'title': 'Northwind', 'edition': 'professional', 'hostURL': 'http://localhost:5656', 'securityOn': True})
check('Lite: opens the database, declares the Studio\'s rules and yours, activates them',
      'if ( fn DataOpen( NULL ) == NO ) then exit fn = NO\nfn DeclareStudioRules\nfn DeclareRules\nif ( fn LogicActivate == NO ) then exit fn = NO' in lite_pages
      and 'WebDataServerUse' not in lite_pages)
check('...the title quoted', 'end fn = @"Northwind \\"Traders\\""' in lite_pages)
check('Professional: the server it was generated for, signing in', 'fn WebDataServerUse( @"http://localhost:5656", YES )' in pro_pages and 'DataOpen' not in pro_pages)
# the app's frame (author, 2026-12-11: full width, deep-blue navigation, a header that stays at the top with the logo,
# the theme, the user and Sign Out; a footer that stays at the bottom with Imagery's copyright; the sign-in's logo;
# "page content should be responsive as well, and resize to the constraints of the container (window)")
prof_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Data Professional.incl'))
lite_rt = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Data Lite.incl'))
app_gen = read(os.path.join(ROOT, 'src', 'AppBuilder', 'App Generator.incl'))
build = fb_fn_void(pages_rt, 'WebAppBuild')
check('the frame: the header first (logo, name, tag-line; theme and user on the right), the footer last',
      build.index('fn WebAppBuildHeader( session, appTitle )') < build.index('fn WebDataBuildSignIn') and build.rstrip().split('\n')[-2:][0].strip() == 'fn WebAppBuildFooter( session )'
      and all(x in fb_fn_void(pages_rt, 'WebAppBuildHeader') for x in ('@"appheader"', '@"HeaderLogo", @"png"', '@"HeaderLogoDark", @"png"', '@"theme"', 'fn WebDataBuildUser( session, @"headerEnd" )'))
      and '@"theme"' not in build, build[-300:])
check('the footer: your copyright and Imagery\'s, from Web Pages.json "brand" (WebGenBrand as web_app_reference.brand)',
      all(x in fb_fn_void(pages_rt, 'WebAppBuildFooter') for x in ('WebAppBrand( @"copyright" )', 'WebAppBrand( @"imagery" )'))
      and all(f'@"{k}"' in gen[gen.index('local fn WebGenBrand('):] for k in war.brand())
      and 'Imagery Business Systems, LLC.' in gen and '"brand" : fn WebGenBrand( projectDict )' in gen)
check('the user in the header: Professional\'s name, initial and Sign Out (signed out: the Sign In card); Lite has none',
      all(x in prof_rt for x in ('void local fn WebDataBuildUser(', '@fn WebDataSignOutClicked', 'void local fn WebDataShowUser(', '@"userName"'))
      and 'void local fn WebDataBuildUser(' in lite_rt)
check('the logos: HeaderLogo (and SignInLogo, Professional) written by AppWriteLogoPair - Project Settings\' logo, else Imagery\'s - and listed as resources',
      'local fn AppWriteLogoPair(' in app_gen and all(x in gen for x in ('@"HeaderLogo.png", @"HeaderLogoDark.png"', '@"SignInLogo.png", @"SignInLogoDark.png"', 'resources \\"HeaderLogo.png\\"', 'resources \\"SignInLogo.png\\"'))
      and 'fn WebResourceImage( @"SignInLogo", @"png" )' in prof_rt)
check('responsive: the frame\'s CSS - full width, deep-blue navigation, sticky header, fixed footer (black in light, its copyright centred), the logo for dark, one column on a phone',
      all(x in css_rt for x in ('.fb-page.container:has(> .fb-appheader) { max-width: none;', '--fb-nav-bg: #112854', '.fb-appheader { position: sticky; top: 0;',
                                '.fb-appfooter { position: fixed;', '--fb-footer-bg: #000000;', 'background: var(--fb-footer-bg);', 'justify-content: center;', ':root[data-fb-theme="dark"] .fb-logodark { display: block; }',
                                '.fb-appheader ~ .fb-shell { grid-template-columns: minmax(0, 1fr); }', '--fb-nav-width: clamp(160px, 18vw, 240px); grid-template-columns: var(--fb-nav-width) minmax(0, 1fr)')))
def _mserver_ok(text):
    m = re.search(r'_mServerStatus = (\d+)', text)
    return bool(m) and int(m.group(1)) > 100


# the menu bar item (author, 2026-12-11: "there is a menu added for Imagery Logic Bank Studio that shows how I want The
# WebApp to behave ... with the favicon and enable the same types of menu options to start and stop the WebApp, and about
# window, as well as control window")
window = read(os.path.join(ROOT, 'src', 'Templates', 'Web', 'Server Window.incl')).replace('\r', '\n')
check('the web app runs in the background: the window hidden at launch, an accessory app; the window brings the Dock icon, closed it goes back (author, 2026-12-11)',
      'window -_serverWindow,' in window and 'NSApplicationActivationPolicyAccessory' in window
      and window.index('fn ServerSetInBackground( YES )') < window.index('fn AppMenusBuild')
      and 'fn ServerSetInBackground( NO )' in window[window.index('void local fn ServerWindowShow'):]
      and '_windowShouldClose && wnd == _serverWindow' in window and 'DialogEventSetBool( NO )' in window and 'WindowOrderOut( _serverWindow )' in window and '_appShouldHandleReopen' in window)
server_c = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Server.incl')).replace('\r', '\n')
events_c = read(os.path.join(ROOT, 'src', 'Runtime', 'Web Events.incl')).replace('\r', '\n')
check('the menu bar item: the favicon (MenuBarIcon.png), the state line, Open, Stop / Start, Show Control Window, Start at Login, About, Quit',
      all(x in window for x in ('fn StatusBarStatusItem( fn StatusBarSystem, NSSquareStatusItemLength )', 'fn ImageNamed( @"MenuBarIcon" )',
                                'StatusItemSetMenu( gServerStatusItem, _mServerStatus )', '(StatusItemRef)fn WebKept(', '@"%@ is running (web %d, nginx %d)"',
                                '@"Open %@"', '@"Stop %@"', 'action = @"Start"', 'action = @"Stop"', '@"Show Control Window"', '@"Start at Login"', '@"About %@"', '@"Quit %@"',
                                'MenuItemSetAction( _mServerStatus, _iServerQuit, @"terminate:" )', 'AppOrderFrontStandardAboutPanel',
                                'case _iServerStartStop  : fn ServerStartStop', 'case _serverStartStopButton : fn ServerStartStop'))
      and _mserver_ok(window))
check('Stop and Start: the toolkit stops listening on both ports and listens again (the sessions stay); Start at Login through SMAppService',
      all(x in server_c for x in ('void FastCGIServerStop( void )', 'void HTTPServerStop( void )', 'dispatch_source_set_cancel_handler( gHTTPListenSource, ^{ close( s ); });',
                                  'if ( gHTTPListenSource != nil ) return 0;', 'toolbox FastCGIServerStop', 'toolbox HTTPServerStop'))
      and 'void local fn WebStopListening' in events_c and 'local fn WebListenAgain( port as long ) as long' in events_c
      and all(x in window for x in ('SMAppService.mainAppService', 'include library "ServiceManagement"', 'fn WebStopListening', 'fn WebListenAgain( _fastCGIPort )')))
check('the menu bar icon: Imagery\'s ib mark, 44 x 44, copied once (yours to replace) and listed as a resource',
      'resources \\"MenuBarIcon.png\\"' in gen and '@"MenuBarIcon.png" ]' in gen
      and all(__import__('PIL.Image', fromlist=['Image']).open(os.path.join(ROOT, d, 'MenuBarIcon.png')).size == (44, 44)
              for d in (os.path.join('src', 'Templates', 'Web'), os.path.join('src', 'WebToolkit', 'Template'), 'src/WebToolkitExample')))
check('both: the page is Web Pages.json\'s', 'fn WebAppBuild( session, fn AppTitle )' in lite_pages and 'fn WebAppBuild( session, fn AppTitle )' in pro_pages)
# where to customize (author, 2026-12-11: "make sure the designer knows where to customize the app with COMMENTS in the
# CODE"): Pages.incl is regenerated and holds nothing of the developer's; EventHandlers.incl is theirs, written once
handlers = read(os.path.join(ROOT, 'src', 'Templates', 'Web', 'EventHandlers.incl'))
hooks = ['local fn AppOwnStarting as BOOL', 'void local fn AppPageBuilt( session as WebSessionRef )', 'void local fn AppMenusBuild',
         'void local fn AppMenu( menuID as long, itemID as long )', 'local fn AppDialog( ev as long, tag as long, wnd as long ) as BOOL',
         'void local fn SessionEnded( session as WebSessionRef )']
check('customize: EventHandlers.incl (yours) has every hook, each with a CUSTOMIZE: comment in it',
      all(h in handlers and '// CUSTOMIZE:' in handlers[handlers.index(h):].split('\nend fn', 1)[0] for h in hooks), [h for h in hooks if h not in handlers])
check('customize: ...copied only when missing (a starting template), and says so',
      'created once, then yours' in handlers and '"EventHandlers.incl"' in gen[gen.index('CFArrayRef        templates = @['):].split('\n', 1)[0])
check('customize: Pages.incl says it is regenerated and where your code goes, and defines no hook of yours',
      all('regenerating overwrites this file - do not edit it' in s and 'EventHandlers.incl' in s and 'CUSTOMIZE:' in s
          and not any(h in s for h in hooks) for s in (lite_pages, pro_pages)))
readme_fn = gen[gen.index('local fn WebGenReadme('):gen.index('end fn = s', gen.index('local fn WebGenReadme('))]
check('customize: README.md says which files are yours and where to customize, written on every generation',
      all(w in readme_fn for w in ('## Where to customize', 'Search the project for `CUSTOMIZE:`', '`EventHandlers.incl`: `AppPageBuilt`',
                                   '`EventHandlers.incl`: `AppOwnStarting`', '| `Web App.glbl`, `Web App.main` | **yours** |', '`Rules.incl`: `DeclareRules`'))
      and 'fn StringWriteToURL( fn WebGenReadme( projectLabel, edition ), fn URLByAppendingPathComponent( folderURL, @"README.md" )' in gen)
check('customize: Web App.glbl marks the ports, your windows\' tags and your globals',
      read(os.path.join(ROOT, 'src', 'WebToolkit', 'Template', 'Web App.glbl')).count('// CUSTOMIZE:') == 3)
check('customize: your start after the generated one, your additions after the pages are built',
      all('end fn = fn AppOwnStarting' in s and 'fn WebAppBuild( session, fn AppTitle )\nfn AppPageBuilt( session )\nend fn' in s for s in (lite_pages, pro_pages)))

model = read_model(pr.northwind_db())
designed = {'pages': [{'title': 'Order Entry', 'icon': 'doc.text', 'parts': []}]}
for entity, display in (('Orders', 'detail'), ('Customers', 'detail'), ('Order Details', 'list')):
    pr.drop(model, designed['pages'][0], entity, display)
designed['pages'][0]['texts'] = [{'id': 't1', 'style': 'label', 'text': 'Order Entry', 'at': 0}]
designed['pages'][0]['parts'][2]['editable'] = True                       # the lines edited in their grid

D = tempfile.mkdtemp()
for edition in ('lite', 'professional'):
    E = os.path.join(D, edition)
    os.makedirs(os.path.join(E, 'Northwind.fbeproj'))
    project = play('WebGenProjectFile', project_env(edition))
    open(os.path.join(E, 'Northwind.fbeproj', 'data.fbproj'), 'w', newline='').write(project.replace('\n', '\r'))
    shutil.copy(os.path.join(ROOT, 'src', 'Templates', 'Project', 'Settings2.plist'), os.path.join(E, 'Northwind.fbeproj'))
    for f in runtime_files(edition):
        shutil.copy(os.path.join(ROOT, 'src', 'Runtime', f), E)
    for f in templates:
        shutil.copy(os.path.join(ROOT, 'src', 'Templates', 'Web', f), E)
    info = plistlib.load(open(os.path.join(E, 'Info.plist'), 'rb'))         # WebGenNameInfoPlist
    info['CFBundleExecutable'] = info['CFBundleName'] = 'Northwind'
    plistlib.dump(info, open(os.path.join(E, 'Info.plist'), 'wb'))
    check(f'{edition}: Info.plist names the executable Northwind.fbeproj builds', plistlib.load(open(os.path.join(E, 'Info.plist'), 'rb'))['CFBundleExecutable'] == 'Northwind')
    if edition == 'lite':
        shutil.copy(os.path.join(ROOT, 'src', 'Templates', 'App', 'Rules.incl'), E)
        open(os.path.join(E, 'Studio Rules.incl'), 'w', newline='').write('// Studio Rules.incl - generated from the project\'s Rules.json\r\rvoid local fn DeclareStudioRules\rend fn\r')
    json.dump({'project': 'Northwind', 'about': '', 'database': '', 'resources': []}, open(os.path.join(E, 'Model.json'), 'w'))   # the Studio writes the real one
    source = lite_pages if edition == 'lite' else pro_pages
    open(os.path.join(E, 'Pages.incl'), 'w', newline='').write(source.replace('\n', '\r'))
    json.dump(war.web_pages(model, designed if edition == 'professional' else None, edition, 'Northwind'), open(os.path.join(E, 'Web Pages.json'), 'w'), indent=2)
    # the logos Generate Web App writes (AppWriteLogoPair): Imagery's when the project has none
    logos = ['HeaderLogo', 'SignInLogo'] if edition == 'professional' else ['HeaderLogo']
    for name in logos:
        shutil.copy(os.path.join(ROOT, 'src', 'Templates', 'App', 'SignInLogo.png'), os.path.join(E, name + '.png'))
        shutil.copy(os.path.join(ROOT, 'src', 'Templates', 'App', 'SignInLogoDark.png'), os.path.join(E, name + 'Dark.png'))
    listed = re.findall(r'^(?:include|resources) "([^"]+)"', project, re.M)
    missing = [f for f in listed if not os.path.exists(os.path.join(E, f))]
    check(f'{edition}: every file data.fbproj lists is in the project', not missing, missing)
    check(f'{edition}: Leaflet (a Map part\'s map) only in Professional, with its licence beside it',
          (('leaflet.js' in listed and 'leaflet.css' in listed and os.path.exists(os.path.join(E, 'Leaflet LICENSE.txt'))) if edition == 'professional'
           else not any(f.startswith('leaflet') for f in listed)), [f for f in listed if 'leaflet' in f])
    check(f'{edition}: Page Edits.incl, the data layer, Web Binding.incl, Web App Pages.incl, EventHandlers.incl (yours), Pages.incl after that',
          listed.index('Page Edits.incl') < listed.index(data_layer(edition)) < listed.index('Web Binding.incl') < listed.index('Web App Pages.incl') < listed.index('EventHandlers.incl') < listed.index('Pages.incl') < listed.index('Server Window.incl'))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'fblint.py'), '--headers', os.path.join(DOCS, 'Toolboxes', 'Headers'), E], capture_output=True, text=True)
    out = r.stdout.strip()
    check(f'{edition}: the generated web project lints clean', r.returncode == 0 and ' 0 problems' in out, out[-3000:])
shutil.rmtree(D)


# Start.command and Stop.command, as the generator writes them: valid shell (shellcheck when installed), then run here
# with stand-ins - a built app that serves the site, an ALS project whose server Start starts, `open` and `osascript`
def scripts(edition, host, als):
    env = {'title': 'Northwind', 'projectLabel': 'Northwind', 'edition': edition, 'hostURL': host, 'alsProject': als}
    return play('WebGenStartScript', env), play('WebGenStopScript', {'title': 'Northwind'})


def free_port():
    import socket
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def port_free(port):
    import socket
    with socket.socket() as s:
        return s.connect_ex(('127.0.0.1', port)) != 0


def site_free():
    return port_free(8090)


SERVE = 'import http.server, sys\nhttp.server.HTTPServer(("127.0.0.1", int(sys.argv[1])), http.server.SimpleHTTPRequestHandler).serve_forever()\n'
W = tempfile.mkdtemp()
try:
    als_port = free_port()
    als_dir = os.path.join(W, "Bob's ALS")                   # a quote in the path: one shell word all the same
    os.makedirs(os.path.join(als_dir, 'database'))
    open(os.path.join(als_dir, 'api_logic_server_run.py'), 'w').write(SERVE.replace('int(sys.argv[1])', str(als_port)))
    start, stop = scripts('professional', f'http://127.0.0.1:{als_port}', os.path.join(als_dir, 'database', 'models.py'))
    lite_start, _ = scripts('lite', '', '')
    check('scripts: Start names the project, its edition, the server, the ALS project quoted',
          'open Northwind.fbeproj' in start and 'EDITION=professional' in start and f"SERVER='http://127.0.0.1:{als_port}'" in start
          and "Bob'\\''s ALS" in start and 'EDITION=lite' in lite_start)
    app = os.path.join(W, 'WebApp')
    os.makedirs(app)
    for name, text in (('Start.command', start), ('Stop.command', stop), ('Lite Start.command', lite_start)):
        open(os.path.join(app, name), 'w').write(text)
        os.chmod(os.path.join(app, name), 0o755)
        r = subprocess.run(['bash', '-n', os.path.join(app, name)], capture_output=True, text=True)
        check(f'scripts: {name} is valid bash', r.returncode == 0, r.stderr)
        if shutil.which('shellcheck'):
            r = subprocess.run(['shellcheck', os.path.join(app, name)], capture_output=True, text=True)
            check(f'scripts: {name} passes shellcheck', r.returncode == 0, r.stdout[-2000:])
    tools_needed = all(shutil.which(t) for t in ('curl', 'pgrep', 'pkill'))
    if not tools_needed or not site_free():
        print('SKIP  scripts: running them (needs curl, pgrep, pkill and port 8090 free)')
    else:
        bin_dir = os.path.join(W, 'bin')
        os.makedirs(bin_dir)
        opened = os.path.join(W, 'opened.txt')
        open(os.path.join(bin_dir, 'open'), 'w').write(
            '#!/bin/bash\ncase "$1" in *.app) nohup "$1/Contents/MacOS/Northwind" > /dev/null 2>&1 & ;; *) echo "$1" >> "' + opened + '" ;; esac\n')
        open(os.path.join(bin_dir, 'osascript'), 'w').write('#!/bin/bash\nexit 1\n')
        for b in ('open', 'osascript'):
            os.chmod(os.path.join(bin_dir, b), 0o755)
        run_env = dict(os.environ, PATH=bin_dir + os.pathsep + os.environ['PATH'])

        def run_script(name, timeout=150):
            # a script's output only (its stdout to a file: a server it starts must not hold a pipe this check waits on)
            log = os.path.join(W, name + '.log')
            with open(log, 'w') as out:
                try:
                    code = subprocess.run([os.path.join(app, name)], stdout=out, stderr=subprocess.STDOUT, env=run_env, timeout=timeout).returncode
                except subprocess.TimeoutExpired:
                    code = -1
            return code, open(log).read()

        code, output = run_script('Start.command')
        check('scripts: Start with nothing built says to build in FutureBasic first', code == 1 and 'build it (Command-B)' in output, output)
        check('...the API Logic Server was started first, from its project (looked up from the model file)',
              os.path.exists(os.path.join(app, '.als.pid')) and os.path.exists(os.path.join(app, 'ALS Server.log')), output)
        macos = os.path.join(app, 'build', 'Northwind.app', 'Contents', 'MacOS')
        os.makedirs(macos)
        open(os.path.join(macos, 'serve.py'), 'w').write(SERVE)
        open(os.path.join(macos, 'Northwind'), 'w').write('#!/bin/bash\nexec python3 "$(dirname "$0")/serve.py" 8090\n')
        os.chmod(os.path.join(macos, 'Northwind'), 0o755)
        code, output = run_script('Start.command')
        check('scripts: Start finds the server answering, starts the built app, opens the browser on http://127.0.0.1:8090/',
              code == 0 and 'API Logic Server answers' in output and '/build/Northwind.app' in output
              and open(opened).read().strip() == 'http://127.0.0.1:8090/', output)
        code, output = run_script('Start.command')
        check('scripts: Start again: the app already running, only the browser', code == 0 and 'already running' in output, output)
        # author, 2026-12-11: "the generated Professional (Web app) still doesn't have the link to the Product page" -
        # a build newer than the app running: Start stops the old one and starts the new (it no longer says "already running")
        time.sleep(1.1)
        resources = os.path.join(app, 'build', 'Northwind.app', 'Contents', 'Resources')
        os.makedirs(resources)
        open(os.path.join(resources, 'Web Pages.json'), 'w').write('{"pages": []}')
        open(os.path.join(app, 'Web Pages.json'), 'w').write('{"pages": [{"title": "Invoice"}]}')
        code, output = run_script('Start.command')
        check('scripts: Start after a new build: the old app stopped, the new one started, the browser opened',
              code == 0 and 'already running' not in output and 'Stopping' in output and 'Starting' in output and not site_free(), output)
        check('scripts: Start says when the app was built before the last Generate Web App (its Web Pages.json differs)',
              'build it again in FutureBasic (Command-B)' in output, output)
        shutil.copy(os.path.join(app, 'Web Pages.json'), os.path.join(resources, 'Web Pages.json'))
        time.sleep(1.1)
        open(os.path.join(app, '.app.started'), 'a').close()
        os.utime(os.path.join(app, '.app.started'))
        code, output = run_script('Start.command')
        check('scripts: Start again, nothing newer: already running, no note', code == 0 and 'already running' in output and 'Command-B' not in output, output)
        code, output = run_script('Stop.command')
        time.sleep(1)
        check('scripts: Stop stops the app and the server Start started', code == 0 and 'Stopping' in output
              and site_free() and port_free(als_port) and not os.path.exists(os.path.join(app, '.als.pid')), output)
        code, output = run_script('Lite Start.command')
        check('scripts: Lite Start: no server, the app, the browser', code == 0 and 'API Logic Server' not in output and 'Starting' in output, output)
        run_script('Stop.command')
        subprocess.run(['pkill', '-f', W], capture_output=True)
finally:
    shutil.rmtree(W, ignore_errors=True)
print('check_web_app: %d failed' % failed)
sys.exit(0 if failed == 0 else 1)
