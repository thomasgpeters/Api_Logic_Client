#!/usr/bin/env python3
"""
check_app_tests - test only: the test app Generate App writes into <project>/Tests/, linted with the runtime.

    check_app_tests.py [<path to FutureBasic_Documentation>]
    check_app_tests.py --help

App Tests Generator.incl (TestsGenGenerate) writes <App> Tests.fbeproj: its data.fbproj lists the edition's data runtime
(Edition.incl, EditionDataRuntimeFiles), Professional's sign-in window, App Tests.incl, the app's rules (Lite) and
App Tests Lite.incl or App Tests Professional.incl; the main program calls AppTestsBegin and AppTestsConnect. FB does
not run here, so this check reads those lists from the generator's source, assembles the project as the generator
does - once Lite, once Professional - and runs fblint on it, so a call to a function that does not exist, a keyword
used as a name or a file out of order fails here instead of in the author's build. It also checks that the test plan's
cases have the reference's wording (tools/app_tests_reference.py) and that the templates the generator copies exist.
"""
import os,re,shutil,subprocess,sys,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
if len(sys.argv)>1 and sys.argv[1] in ('-h','--help'): print(__doc__); sys.exit(0)
DOCS=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'..','FutureBasic_Documentation')
if not os.path.isdir(DOCS): DOCS=os.path.join(ROOT,'..','futurebasic_documentation')
def src(*p): return open(os.path.join(ROOT,'src',*p),newline='').read().replace('\r','\n')
gen=src('AppBuilder','App Tests Generator.incl'); edition=src('AppBuilder','Edition.incl')
ref=open(os.path.join(HERE,'app_tests_reference.py')).read()
LIT=re.compile(r'@"((?:[^"\\]|\\.)*)"')
def fn_body(text,name):
    b=text[text.index('local fn '+name):]; e=b.index('\nend fn'); return b[:b.index('\n',e+1)]
failures=[]
def check(ok,what):
    print(('ok    ' if ok else 'FAIL  ')+what)
    if not ok: failures.append(what)

# the files, from the generator's own lists
ARR=re.compile(r'@\[([^\]]*)\]')
pro_data,lite_data=[LIT.findall(a) for a in ARR.findall(fn_body(edition,'EditionDataRuntimeFiles'))]
runtime=fn_body(gen,'TestsGenRuntimeFiles')
pro_extra=LIT.findall(ARR.findall(runtime)[0])
check(pro_extra==['Pill Buttons.incl','App Sign In.incl'],'Professional adds the sign-in window and its buttons')
check('@"App Tests.incl"' in runtime,'App Tests.incl is in the test project')
connect=LIT.findall(fn_body(gen,'TestsGenConnectFile( '))
check(connect==['App Tests Professional.incl','App Tests Lite.incl'],'each edition connects through its own file')
for t in ['App Tests Globals.glbl','run_tests.sh','README.md']:
    check(f'@"Tests", @"{t}"' in gen and os.path.exists(os.path.join(ROOT,'src','Templates','Tests',t)),f'the template {t} exists and is copied')

# the plan's wording is the reference's
titles=['The app opens','Each page opens','Light and dark','About','Settings','Sign in','The list','Paging','Grid and Tiles','Search',
        'Details','New','Required','Change','Computed fields','Delete','Business rules','Automated tests']
for t in titles: check(f'@"{t}"' in gen and f"'{t}'" in ref or f'"{t}"' in ref and f'@"{t}"' in gen,f'the plan has "{t}" as the reference does')
for phrase in ['goes up by 1, then back down by 1.','is computed again:','The save is refused with','☐ Pass ☐ Fail','Rows 1-… of …']:
    check(phrase in gen and phrase in ref,f'the plan says "{phrase}" as the reference does')

def project(ed):
    files=(pro_data+pro_extra if ed=='Professional' else lite_data)+['App Tests.incl']
    lines=['// "Globals" 1','include "App Tests Globals.glbl"','// "Runtime" 1']+[f'include "{f}"' for f in files]
    if ed=='Lite': lines+=['// "Rules" 1','include "Studio Rules.incl"','include "Rules.incl"']
    lines+=['// "Tests" 1',f'include "App Tests {ed}.incl"','// "Main" 1','include "Northwind Tests.main"']
    return files,lines
for ed in ['Lite','Professional']:
    T=tempfile.mkdtemp()
    files,lines=project(ed)
    for f in files+[f'App Tests {ed}.incl']: shutil.copy(os.path.join(ROOT,'src','Runtime',f),T)
    shutil.copy(os.path.join(ROOT,'src','Templates','Tests','App Tests Globals.glbl'),T)
    if ed=='Lite':
        shutil.copy(os.path.join(ROOT,'src','Templates','App','Rules.incl'),T)
        open(os.path.join(T,'Studio Rules.incl'),'w',newline='').write('// Studio Rules.incl\r\rvoid local fn DeclareStudioRules\rend fn\r')
    host='http://localhost:5656' if ed=='Professional' else ''
    main=('/*\r *   Northwind Tests\r */\r\ron appevent fn AppTestsAppEvent\r\r'
          'fn AppTestsBegin( @"Northwind" )\r'+('fn DeclareStudioRules\rfn DeclareRules\r' if ed=='Lite' else '')+f'fn AppTestsConnect( @"{host}", NO )\r\rHandleEvents\r')
    check('fn DeclareStudioRules' in fn_body(gen,'TestsGenMainProgram') and 'EditionRulesInApp' in fn_body(gen,'TestsGenMainProgram'),f'{ed}: the main program declares the rules in a Lite app')
    check('fn AppTestsBegin( @\\"%@\\" )' in gen and 'fn AppTestsConnect( @\\"%@\\", %@ )' in gen and 'on appevent fn AppTestsAppEvent' in gen,f'{ed}: the main program calls AppTestsBegin and AppTestsConnect')
    open(os.path.join(T,'Northwind Tests.main'),'w',newline='').write(main)
    os.makedirs(os.path.join(T,'Northwind Tests.fbeproj')); open(os.path.join(T,'Northwind Tests.fbeproj','data.fbproj'),'w').write('\n'.join(lines)+'\n')
    r=subprocess.run([sys.executable,os.path.join(HERE,'fblint.py'),'--headers',os.path.join(DOCS,'Toolboxes','Headers'),T],capture_output=True,text=True)
    out=(r.stdout+r.stderr).strip().splitlines()
    check(r.returncode==0 and out and out[-1].endswith(' 0 problems'),f'{ed}: the test project lints ({out[-1] if out else "no output"})')
    if r.returncode: print('\n'.join(out[-15:]))
    shutil.rmtree(T)
print('check_app_tests: '+('FAIL' if failures else 'OK'))
sys.exit(1 if failures else 0)
