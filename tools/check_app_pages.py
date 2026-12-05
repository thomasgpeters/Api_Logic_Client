#!/usr/bin/env python3
"""
check_app_pages - test only: the App Pages.incl the generator writes, linted with the runtime.

    check_app_pages.py [<path to FutureBasic_Documentation>]
    check_app_pages.py --help

The generator (App Generator.incl, AppPagesSource) builds App Pages.incl as text. FB does not
run here, so this check reads AppPagesSource from the generator's source and plays its string
building for two entities (Customer, Order): each MutableStringAppendString, StringWithFormat,
and the loop over the model's entities. It writes the result into a temporary project with the
real runtime (src/Runtime) - once as a Lite app, once as a Professional one -, the app templates (src/Templates/App) and bindings written as Binding Generator.incl writes them (with a page part's call),
then runs fblint on it, so a generated call to a function that does not exist, a keyword used
as a name or an unbalanced block fails here instead of in the author's build.
"""
import re,os,shutil,sys,subprocess,tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
if len(sys.argv)>1 and sys.argv[1] in ('-h','--help'):
    print(__doc__); sys.exit(0)
DOCS=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'..','FutureBasic_Documentation')
if not os.path.isdir(DOCS): DOCS=os.path.join(ROOT,'..','futurebasic_documentation')
gen=open(os.path.join(ROOT,'src','AppBuilder','App Generator.incl'),newline='').read().replace('\r','\n')
src=gen[gen.index('local fn AppPagesSource('):]
src=src[:src.index('\nend fn = s\n')+len('\nend fn = s')]
body=src[src.index('long               index')+len('long               index'):src.rindex('end fn = s')]
D=tempfile.mkdtemp()
os.makedirs(D+'/genapp')
res=[{'name':'Customer','formNib':'CustomerForm','listNib':'CustomerList'},{'name':'Order','formNib':'OrderForm','listNib':'OrderList'}]
LIT=re.compile(r'@"((?:[^"\\]|\\.)*)"')
def unesc(t): return t.replace('\\n','\n').replace('\\"','"').replace('\\\\','\\')
out=[]
def pre(n): return n[0].lower()+n[1:]
def ev(e,env):
    e=e.strip()
    if e=='index': return str(env['index'])
    if e in('name','prefix'): return env[e]
    if 'AppSearchFieldsLiteral' in e: return '@{ @"name":@"Name", @"title":@"Name", @"kind":@"text" }, @{ @"name":@"Since", @"title":@"Since", @"kind":@"date" }, @{ @"name":@"Id", @"title":@"Id", @"kind":@"key" }'
    if 'AppTilesCall' in e: return f'fn RecordTilesShow( {env["index"]}, records, @"Name", @[ @"City", @"Phone" ], @[ @"City", @"Phone" ] )'
    if 'XibResourcePrefix' in e: return pre(env['resource']['name'])
    if 'formNib' in e: return env['resource']['formNib']
    if 'listNib' in e: return env['resource']['listNib']
    if 'DictionaryObjectForKey( resource, @"name" )' in e: return env['resource']['name']
    if 'TypeMapDefaultTitle' in e: return env['name']+'s'
    if '@"icon"' in e: return 'person.2'
    if 'appSymbol' in e: return 'building.2'
    if 'tagline' in e: return 'Tag'
    if 'copyright' in e: return '(c) Co'
    raise Exception(e)
def split_args(t):
    a,d,c,q=[],0,'',False
    i=0
    while i<len(t):
        ch=t[i]
        if q:
            c+=ch
            if ch=='\\': c+=t[i+1]; i+=2; continue
            if ch=='"': q=False
        else:
            if ch=='"': q=True
            if ch=='(': d+=1
            if ch==')': d-=1
            if ch==',' and d==0: a.append(c); c=''; i+=1; continue
            c+=ch
        i+=1
    a.append(c); return a
lines=body.strip('\n').split('\n')
def run(lines,env):
    i=0
    while i<len(lines):
        l=lines[i].strip()
        if l.startswith('for resource in'):
            j=i+1
            while lines[j].strip()!='next': j+=1
            for r in res:
                env['resource']=r; run(lines[i+1:j],env)
            i=j+1; continue
        if l=='index = 0': env['index']=0
        elif l=='index++': env['index']+=1
        elif re.match(r'name\s*=',l): env['name']=env['resource']['name']
        elif re.match(r'prefix\s*=',l): env['prefix']=pre(env['resource']['name'])
        elif l.startswith('MutableStringAppendString( s, fn StringWithFormat('):
            inner=l[len('MutableStringAppendString( s, fn StringWithFormat('):l.rindex(') )')]
            args=split_args(inner)
            fmt=unesc(LIT.search(args[0]).group(1))
            vals=iter([ev(a,env) for a in args[1:]])
            out.append(re.sub(r'%(ld|@)',lambda m: next(vals),fmt))
        elif l.startswith('MutableStringAppendString( s, @"'):
            out.append(unesc(LIT.search(l).group(1)))
        elif l=='' or l.startswith('//'): pass
        else: raise Exception('?? '+l)
        i+=1
run(lines,{'index':0})
G=D+'/genapp'
open(G+'/App Pages.incl','w',newline='').write(''.join(out).replace('\n','\r'))
tags=''
for k,r in enumerate(res):
    p=pre(r['name'])
    tags+=f'_{p}View = {100+k*100}\r_{p}Name = {101+k*100}\r_{p}Since = {102+k*100}\r_{p}List = {20010+k*10}\r_{p}ListScroll = {20011+k*10}\r_{p}ListTable = {20012+k*10}\r_{p}ViewHeight = 300\r'
# a page part (Page Parts.incl, XIB Generator.incl XibGeneratePart): its own constants, the binding given its tags
tags+='\r// Order Entry: Customer, part 2  ( Order Entry - Customer Form.xib )\r_orderEntryCustomerView = 10100\r_orderEntryCustomerName = 10101\r_orderEntryCustomerList = 30100\r_orderEntryCustomerListScroll = 30101\r_orderEntryCustomerListTable = 30102\r'
open(G+'/Model Tags.incl','w',newline='').write('/*\r *   Model Tags.incl - every view and control tag (as XIB Generator.incl writes it)\r */\r'+tags)
for r in res:
    n=r['name']
    p=pre(n)
    # as Binding Generator.incl writes it: the ...At functions on any Form or List, the entity's own page wrapping them
    src=f"""/*
 *   {n} Binding.incl (as Binding Generator.incl writes it)
 */

// record -> a {n} Form
void local fn {n}RecordToFormAt( aRecord as CFDictionaryRef, formTag as long )
fn BindingShowText( formTag + _{p}Name - _{p}View, aRecord, @"Name" )
fn BindingShowDate( formTag + _{p}Since - _{p}View, aRecord, @"Since" )
end fn

void local fn {n}RecordToForm( aRecord as CFDictionaryRef )
fn {n}RecordToFormAt( aRecord, _{p}View )
end fn


local fn {n}FormToRecordAt( formTag as long ) as CFMutableDictionaryRef
CFMutableDictionaryRef aRecord = fn MutableDictionaryNew
fn BindingTakeText( aRecord, @"Name", formTag + _{p}Name - _{p}View )
fn BindingTakeDate( aRecord, @"Since", formTag + _{p}Since - _{p}View )
end fn = aRecord

local fn {n}FormToRecord as CFMutableDictionaryRef
end fn = fn {n}FormToRecordAt( _{p}View )


void local fn {n}FormSetUpAt( formTag as long )
fn BindingFillChoices( formTag + _{p}Name - _{p}View, @[ @"A", @"B" ] )
end fn

void local fn {n}FormSetUp
fn {n}FormSetUpAt( _{p}View )
end fn


local fn {n}Lookups as CFArrayRef
end fn = @[]


void local fn {n}FillLookupAt( lookupEntity as CFStringRef, records as CFArrayRef, formTag as long )
if ( fn StringIsEqual( lookupEntity, @"Region" ) ) then fn BindingFillLookup( formTag + _{p}Name - _{p}View, records, @"Id", @"Name" )
end fn

void local fn {n}FillLookup( lookupEntity as CFStringRef, records as CFArrayRef )
fn {n}FillLookupAt( lookupEntity, records, _{p}View )
end fn


void local fn {n}RecordsToListAt( records as CFArrayRef, tableTag as long )
CFMutableArrayRef      rows = fn MutableArrayNew
CFMutableDictionaryRef row
CFDictionaryRef        aRecord

for aRecord in records
row = fn MutableDictionaryNew
MutableDictionarySetObjectForKey( row, fn BindingString( aRecord, @"Name" ), @"Name" )
MutableArrayAddObject( rows, row )
next
TableViewSetData( tableTag, rows )
TableViewReloadData( tableTag )
if ( fn ArrayCount( rows ) > 0 ) then TableViewScrollRowToVisible( tableTag, 0 )   // start at the first row
end fn

void local fn {n}RecordsToList( records as CFArrayRef )
fn {n}RecordsToListAt( records, _{p}ListTable )
end fn
"""
    if n=='Customer':
        # a page part calls the same binding with its own tags (phase 4 generates these calls in App Pages.incl)
        src+="""

void local fn OrderEntryCustomerShow( aRecord as CFDictionaryRef )
fn CustomerRecordToFormAt( aRecord, _orderEntryCustomerView )
fn CustomerRecordsToListAt( @[ aRecord ], _orderEntryCustomerListTable )
end fn
"""
    open(G+f'/{n} Binding.incl','w',newline='').write(src.replace('\n','\r'))
R=os.path.join(ROOT,'src')+'/'
COMMON=['Pill Buttons.incl','App Shell.incl','Binding Support.incl','Auto Complete.incl','Record Popover.incl','Record Tiles.incl','Record Search.incl','App Toolbar.incl']
# the two editions' runtime, as Edition.incl lists it: the data layer, the shared files, the Settings part, the window
EDITIONS={
  'Lite':(['Data SQLite.incl','DataObject.glbl','DataObject_Super.incl','DataObject.incl','Data Model.incl','Data Records.incl','Logic Rules.incl','Logic Row.incl','Logic Engine.incl','App Data Lite.incl']+COMMON+['App Settings Database.incl','App Settings.incl'], True),
  'Professional':(['Data Model.incl','ALS Client.incl','App Data Professional.incl']+COMMON+['App Sign In.incl','App Settings Server.incl','App Settings.incl'], False),
}
failed=0
for edition,(files,rulesInApp) in EDITIONS.items():
    E=D+'/'+edition
    shutil.copytree(G,E)
    for f in files:
        shutil.copy(R+'Runtime/'+f,E)
    for f in ['App Globals.glbl','EventHandlers.incl','Menus.incl','Theme.incl']+(['Rules.incl'] if rulesInApp else []):
        shutil.copy(R+'Templates/App/'+f,E)
    if rulesInApp:
        open(E+'/Studio Rules.incl','w',newline='').write('// Studio Rules.incl - the rules kept in the Studio (as Rules Bridge.incl writes it)\r\rvoid local fn DeclareStudioRules\rend fn\r')
    run_ = subprocess.run([sys.executable, os.path.join(HERE,'fblint.py'), '--headers', os.path.join(DOCS,'Toolboxes','Headers'), E], capture_output=True, text=True)
    print(edition+': '+run_.stdout.strip())
    if not( run_.returncode == 0 and ' 0 problems' in run_.stdout ): failed+=1
print('check_app_pages: %d failed' % failed)
shutil.rmtree(D)
sys.exit(0 if failed==0 else 1)
