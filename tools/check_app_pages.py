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
then runs fblint on it - a page per entity (Lite and Professional) and the pages designed (Professional: a driver and
the parts associated with it, the navigation bar listing only the pages) - so a generated call to a function that does not exist, a keyword used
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
def source_body(name):
    src=gen[gen.index('local fn '+name+'('):]
    src=src[:src.index('\nend fn = s\n')+len('\nend fn = s')]
    return src[src.index('long               index')+len('long               index'):src.rindex('end fn = s')]
body=source_body('AppPagesSource')
assoc_body=source_body('AppAssociationsSource')     # App Associations.incl: written beside App Pages.incl
if '@"Page Links.incl"' not in gen: print('FAIL  Page Links.incl is not in the runtime the generator copies'); sys.exit(1)
D=tempfile.mkdtemp()
os.makedirs(D+'/genapp')
res=[{'name':'Customer','formNib':'CustomerForm','listNib':'CustomerList'},{'name':'Order','formNib':'OrderForm','listNib':'OrderList'}]
LIT=re.compile(r'@"((?:[^"\\]|\\.)*)"')
def unesc(t): return t.replace('\\n','\n').replace('\\"','"').replace('\\\\','\\')
def pre(n): return n[0].lower()+n[1:]
SEARCH='@{ @"name":@"Name", @"title":@"Name", @"kind":@"text" }, @{ @"name":@"Since", @"title":@"Since", @"kind":@"date" }, @{ @"name":@"Id", @"title":@"Id", @"kind":@"key" }'
def tiles(i): return f'fn RecordTilesShow( {i}, records, @"Name", @[ @"City", @"Phone" ], @[ @"City", @"Phone" ], @[ @"", @"currency" ] )'
LIST_MASK,TOP_MASK,BOTTOM_MASK='NSViewWidthSizable + NSViewHeightSizable','NSViewWidthSizable + NSViewMinYMargin','NSViewWidthSizable + NSViewMaxYMargin'
def card(kind,prefix,nib,title,mask,footer='',headerLook='',footerLook='NULL'):
    extra={'footer':footer,'headerLook':headerLook,'footerLook':footerLook}
    if kind=='list': return {'kind':'list','tag':f'_{prefix}List','table':f'_{prefix}ListTable','height':'','nib':nib,'title':title,'mask':mask,**extra}
    return {'kind':'form','tag':f'_{prefix}View','table':'','height':f'_{prefix}ViewHeight','nib':nib,'title':title,'mask':mask,**extra}
# a text block (AppTextCard): a label or a paragraph among the cards, its tag _shellTextBase + page * 100 + its index
def text_card(tag,words,style,mask,look='NULL'):
    return {'kind':'text','tag':str(tag),'table':'','height':'','nib':'','title':'','mask':mask,'footer':'','headerLook':'','footerLook':'NULL',
            'text':words,'style':style,'look':look}
def views(cards): return ', '.join(f'fn NumberWithInteger( {c["tag"]} ), fn NumberWithInteger( {c["tag"]} + _shellCardTagOffset )' for c in cards)
def finish(spec,links='',linkButtons='',linkViews='',inNav='YES'):
    spec['views']=views(spec['cards'])+linkViews; spec['gaps']=str(len(spec['cards'])-1)
    spec['links']=links; spec['linkButtons']=linkButtons; spec['inNav']=inNav
    spec['driverForm']=spec['parts'][0]['form']; spec['driverTable']=spec['parts'][0]['table']; spec['driverEditable']=spec['parts'][0]['editable']
    return spec
# PD-5: editable ('1' or ''), edit ('form', 'grid' or '': read-only), rows (a grid's + and - control)
def part(entity,form,table,n,editable='1',edit='form',rows='',map='',mirror=''): return {'entity':entity,'form':form,'table':table,'number':str(n),'associated':'1' if n>0 else '','editable':editable,'edit':edit,'rows':rows,'map':map,'mirror':mirror}
# a Map part (Professional, 2026-12-11): its RecordMapMake line, as AppMapCall writes it
def map_call(prefix): return f'fn RecordMapMake( _{prefix}ListTable, _{prefix}List, @"Latitude", @"Longitude", @"Name", @"City", @"" )'
# as App Generator.incl's AppEntitySpecs makes them: one page per entity, its List above its Form
def entity_specs():
    out=[]
    for i,r in enumerate(res):
        n,p=r['name'],pre(r['name'])
        out.append(finish({'title':n+'s','icon':'person.2','entity':n,'search':SEARCH,'associations':'','tiles':tiles(i),'tilesList':f'_{p}List',
            'splitList':f'_{p}List','splitForm':f'_{p}View','parts':[part(n,f'_{p}View',f'_{p}ListTable',0)],
            'cards':[card('list',p,r['listNib'],n+'s List',LIST_MASK),card('form',p,r['formNib'],n+'s Details',BOTTOM_MASK)]}))
    return out
# as AppDesignedSpecs makes them (Professional, Pages.json): "Order Entry" - an Order (Detail, the driver, editable), its
# Customer (Detail, the parent, editable in its Form), every Order (List, edited in its grid) - and "Customers" (one List
# with detail, read-only: its Form shown, not edited; no New, Save or Delete)
def designed_specs():
    entry=finish({'title':'Order Entry','icon':'doc.text','entity':'Order','search':SEARCH,'tiles':'','tilesList':'','splitList':'','splitForm':'',
        'associations':'@{ @"part":@"1", @"entity":@"Customer", @"from":@"0", @"how":@"parent", @"fks":@[ @"CustomerId" ], @"parentKeys":@[ @"Id" ], @"form":@"1", @"list":@"1", @"edit":@"form", @"readOnly":@[  ] }, '
                    '@{ @"part":@"2", @"entity":@"Order", @"from":@"0", @"how":@"all", @"fks":@[], @"parentKeys":@[], @"form":@"", @"list":@"1", @"edit":@"grid", @"readOnly":@[ @"Id" ] }, '
                    '@{ @"part":@"3", @"entity":@"Order", @"from":@"0", @"how":@"same", @"fks":@[], @"parentKeys":@[], @"form":@"1", @"list":@"", @"edit":@"form", @"readOnly":@[  ], @"extends":@"1" }',
        'parts':[part('Order','_orderEntryOrderView','',0),part('Customer','_orderEntryCustomerView','_orderEntryCustomerListTable',1,map=map_call('orderEntryCustomer')),part('Order','','_orderEntryOrder2ListTable',2,'1','grid','_orderEntryOrder2ListRows'),part('Order','_orderEntryOrder3View','',3)],
        # headers, footers and text blocks (2026-12-08): a label at the top, the driver's header with a look, a footer
        # under the Customer List, a paragraph (two lines, a quote in it) at the foot
        'cards':[text_card(400000,'Order Entry','label',TOP_MASK,'@{ @"align":@"center", @"size":@"20" }'),
                 card('form','orderEntryOrder','Order Entry - Order Form','The order',TOP_MASK,headerLook='@{ @"bold":@"1", @"colour":@"accent" }'),
                 card('list','orderEntryCustomer','Order Entry - Customer List','Customers List',LIST_MASK+' + NSViewMinYMargin + NSViewMaxYMargin',footer='The customer who placed the order'),
                 card('form','orderEntryCustomer','Order Entry - Customer Form','Customers Details','NSViewWidthSizable + NSViewMinYMargin + NSViewMaxYMargin'),
                 card('list','orderEntryOrder2','Order Entry - Order 2 List','Orders List',LIST_MASK+' + NSViewMinYMargin + NSViewMaxYMargin'),
                 card('form','orderEntryOrder3','Order Entry - Order 3 Form','Orders Details','NSViewWidthSizable + NSViewMinYMargin + NSViewMaxYMargin',footer='Saved with the order'),
                 text_card(400001,'Thank you for your order.\\nPrices include \\"tax\\".','paragraph',BOTTOM_MASK)]},
        # PD-1 (2026-12-10): the Customer part's link to the Customers page (AppDesignedLinks): its button, its literal
        links='@{ @"tag":@"65000", @"fromPart":@"1", @"page":@"1", @"title":@"Customers", @"how":@"same", @"fks":@[  ], @"parentKeys":@[  ] }'
              ', @{ @"tag":@"65001", @"fromPart":@"2", @"page":@"1", @"title":@"Customers", @"how":@"parent", @"fks":@[ @"CustomerID" ], @"parentKeys":@[ @"CustomerID" ] }',
        linkButtons='fn ShellCardLink( _orderEntryCustomerList, 65000, @"Customers", 0, '+LIST_MASK+' + NSViewMinYMargin + NSViewMaxYMargin )   // its link: Open Customers (Back returns here)\n'
                    # PD-1b (2026-12-11): a parent link through one key - its button on the card and in the List's rows
                    'fn ShellCardLink( _orderEntryOrder2List, 65001, @"Customers", 0, '+LIST_MASK+' + NSViewMinYMargin + NSViewMaxYMargin )   // its link: Open Customers (Back returns here)\n'
                    'fn ShellRowLink( _orderEntryOrder2ListTable, @"linkCustomerID", 65001 )   // and in its rows, beside CustomerID\n',
        linkViews=', fn NumberWithInteger( 65000 ), fn NumberWithInteger( 65001 )')
    cust=finish({'title':'Customers','icon':'person.2','entity':'Customer','search':SEARCH,'associations':'','tiles':tiles(1),'tilesList':'_customersCustomerList',
        'splitList':'_customersCustomerList','splitForm':'_customersCustomerView','parts':[part('Customer','_customersCustomerView','_customersCustomerListTable',0,'','')],
        'cards':[card('list','customersCustomer','Customers - Customer List','Customers List',LIST_MASK),card('form','customersCustomer','Customers - Customer Form','Customers Details',BOTTOM_MASK)]},inNav='NO')
    # a page whose driver is a Map (2026-12-11): the Customers as pins, no Grid / Tiles switch, their Orders under it
    where=finish({'title':'Customer Map','icon':'map','entity':'Customer','search':SEARCH,'tiles':'','tilesList':'','splitList':'','splitForm':'',
        'associations':'@{ @"part":@"1", @"entity":@"Order", @"from":@"0", @"how":@"children", @"fks":@[ @"CustomerId" ], @"parentKeys":@[ @"Id" ], @"form":@"", @"list":@"1", @"edit":@"", @"readOnly":@[  ] }',
        'parts':[part('Customer','','_customerMapCustomerListTable',0,'','',map=map_call('customerMapCustomer')),part('Order','','_customerMapOrderListTable',1,'','')],
        'cards':[card('list','customerMapCustomer','Customer Map - Customer List','Customers Map',LIST_MASK),card('list','customerMapOrder','Customer Map - Order List','Orders List',LIST_MASK)]})
    # a List and a Map below it (author, 2026-12-11: "Map has all the points, but highlights the selected item in the
    # list - list or tiles linked with Map"): the Map follows the List by same, so it shows the List's records
    linked=finish({'title':'Customers and Map','icon':'map','entity':'Customer','search':SEARCH,'tiles':tiles(3),'tilesList':'_linkedCustomerList','splitList':'','splitForm':'',
        'associations':'@{ @"part":@"1", @"entity":@"Customer", @"from":@"0", @"how":@"same", @"fks":@[], @"parentKeys":@[], @"form":@"", @"list":@"1", @"edit":@"", @"readOnly":@[  ] }',
        'parts':[part('Customer','','_linkedCustomerListTable',0,'',''),part('Customer','','_linkedCustomer2ListTable',1,'','',map=map_call('linkedCustomer2'),mirror='1')],
        'cards':[card('list','linkedCustomer','Customers and Map - Customer List','Customers List',LIST_MASK),card('list','linkedCustomer2','Customers and Map - Customer 2 List','Customers Map',LIST_MASK)]})
    return [entry,cust,where,linked]
def ev(e,env):
    e=e.strip()
    m=re.fullmatch(r'fn AppQuote\( (.*) \)',e)
    if m: return ev(m.group(1),env)
    m=re.fullmatch(r'fn DictionaryObjectForKey\( (\w+), @"(\w+)" \)',e)
    if m: return env[m.group(1)][m.group(2)]
    m=re.fullmatch(r'fn DictionaryObjectForKey\( (.*), @"(\w+)" \)',e)
    if m: return ev(m.group(1),env)[m.group(2)]
    m=re.fullmatch(r'fn ArrayObjectAtIndex\( (.*), 0 \)',e)
    if m: return ev(m.group(1),env)[0]
    if e=='index': return str(env['index'])
    if e=='fn AppSpecMirrorTable( spec )': return next((p['table'] for p in env['spec']['parts'] if p.get('mirror')),'')
    if 'tagline' in e: return 'Tag'
    if 'copyright' in e: return '(c) Co'
    if 'appSymbol' in e: return 'building.2'
    raise Exception(e)
def cond(c,env):
    c=c.strip()
    if c.startswith('( ') and c.endswith(' )'): c=c[2:-2]
    if ' && ' in c: return all(cond(x,env) for x in c.split(' && '))
    if c=='fn AppSpecsHaveMap( specs )': return any(p.get('map') for sp in env['specs'] for p in sp['parts'])
    m=re.fullmatch(r'fn StringLength\( (.*) \) > 0',c)
    if m: return len(ev(m.group(1),env))>0
    m=re.fullmatch(r'fn StringLength\( (.*) \) == 0',c)
    if m: return len(ev(m.group(1),env))==0
    m=re.fullmatch(r'fn StringIsEqual\( (.*), @"(\w+)" \)',c)
    if m: return ev(m.group(1),env)==m.group(2)
    raise Exception('cond '+c)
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
assoc_lines=assoc_body.strip('\n').split('\n')
def stmt(l,env,out):
    if l.startswith('MutableStringAppendString( s, fn StringWithFormat('):
        inner=l[len('MutableStringAppendString( s, fn StringWithFormat('):l.rindex(') )')]
        args=split_args(inner)
        fmt=unesc(LIT.search(args[0]).group(1))
        vals=iter([ev(a,env) for a in args[1:]])
        out.append(re.sub(r'%(ld|@)',lambda m: next(vals),fmt))
    elif l.startswith('MutableStringAppendString( s, @"'):
        out.append(unesc(LIT.search(l).group(1)))
    elif l=='index = 0': env['index']=0
    elif l=='index++': env['index']+=1
    elif re.match(r'\w+ = fn DictionaryObjectForKey\(',l):
        v,e=l.split(' = ',1); env[v]=ev(e,env)
    elif l=='' or l.startswith('//'): pass
    else: raise Exception('?? '+l)
def block_end(lines,i,opens,closes):
    depth=0
    for j in range(i,len(lines)):
        t=lines[j].strip()
        if any(t.startswith(o) for o in opens) and ' then ' not in t: depth+=1
        if t in closes:
            depth-=1
            if depth==0: return j
    raise Exception('no end')
def run(lines,env,out):
    i=0
    while i<len(lines):
        l=lines[i].strip()
        m=re.fullmatch(r'for (\w+) in (\w+)',l)
        if m:
            j=block_end(lines,i,['for '],['next'])
            for item in env[m.group(2)]:
                env[m.group(1)]=item; run(lines[i+1:j],env,out)
            i=j+1; continue
        if l.startswith('if ( ') and ' then ' in l:
            d=0
            for k,ch in enumerate(l[3:],3):     # the condition: up to its closing parenthesis
                d+=ch=='('; d-=ch==')'
                if d==0: break
            assert l[k+1:k+7]==' then ', l
            if cond(l[3:k+1],env): stmt(l[k+7:],env,out)
            i+=1; continue
        m=re.fullmatch(r'if (\(.*\))',l)
        if m:
            j=block_end(lines,i,['if '],['end if'])
            inner=lines[i+1:j]; depth=0; k=None
            for n,t in enumerate(inner):
                t=t.strip()
                if t.startswith('if ') and ' then ' not in t: depth+=1
                if t=='end if': depth-=1
                if t=='else' and depth==0: k=n
            yes,no=(inner,[]) if k is None else (inner[:k],inner[k+1:])
            run(yes if cond(m.group(1),env) else no,env,out)
            i=j+1; continue
        stmt(l,env,out); i+=1
def generate(specs,which=None):
    out=[]
    run(which or lines,{'index':0,'specs':specs},out)
    return ''.join(out)
G=D+'/genapp'
tags=''
for k,r in enumerate(res):
    p=pre(r['name'])
    tags+=f'_{p}View = {100+k*100}\r_{p}Name = {101+k*100}\r_{p}Since = {102+k*100}\r_{p}List = {20010+k*10}\r_{p}ListScroll = {20011+k*10}\r_{p}ListTable = {20012+k*10}\r_{p}ViewHeight = 300\r'
# a page part (Page Parts.incl, XIB Generator.incl XibGeneratePart): its own constants, the binding given its tags
# the page parts (Page Parts.incl, XIB Generator.incl XibGeneratePart): their own constants, the binding given their tags
for p,base in (('orderEntryOrder',10000),('orderEntryCustomer',10100),('orderEntryOrder2',10200),('customersCustomer',10300),('orderEntryOrder3',10400),('customerMapCustomer',10500),('customerMapOrder',10600),('linkedCustomer',10700),('linkedCustomer2',10800)):
    tags+=f'\r// a page part\r_{p}View = {base}\r_{p}ViewHeight = 200\r_{p}List = {base+20000}\r_{p}ListScroll = {base+20001}\r_{p}ListTable = {base+20002}\r'
tags+='_orderEntryOrder2ListRows = 30203\r'                 # an edited grid's + and - (PD-5)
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

fn ListLookupsRegister( @"{n}", @"RegionId", @"Region", @"Id", @"Name" )   // shown by the Region's Name
for aRecord in records
row = fn MutableDictionaryNew
MutableDictionarySetObjectForKey( row, fn BindingString( aRecord, @"Name" ), @"Name" )
MutableDictionarySetObjectForKey( row, fn ListLookupText( @"{n}", @"RegionId", aRecord ), @"RegionId" )
MutableArrayAddObject( rows, row )
next
fn ListPagingSetRows( tableTag, rows )         // a page of them, with First / Previous / Next / Last and Max rows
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
def common(edition):          # AppRuntimeFiles: Record Map.incl (MapKit) only in a Professional app
    return ['Pill Buttons.incl','App Shell.incl','Binding Support.incl','List Lookups.incl','List Paging.incl','Auto Complete.incl','Record Popover.incl','List Notes.incl','Record Tiles.incl']+(['Record Map.incl'] if edition=='Professional' else [])+['Record Search.incl','App Toolbar.incl','Page Links.incl','Row Editor.incl']
# the two editions' runtime, as Edition.incl lists it: the data layer, the shared files, the Settings part, the window
EDITIONS={
  'Lite':(['Data SQLite.incl','DataObject.glbl','DataObject_Super.incl','DataObject.incl','Data Model.incl','Display Formats.incl','Data Records.incl','Logic Rules.incl','Logic Row.incl','Logic Engine.incl','Page Edits.incl','App Data Lite.incl']+common('Lite')+['App Settings Database.incl','App Settings.incl'], True),
  'Professional':(['Data Model.incl','Display Formats.incl','ALS Client.incl','Page Edits.incl','App Data Professional.incl']+common('Professional')+['App Sign In.incl','App Settings Server.incl','App Settings.incl'], False),
}
failed=0
# the runtime's tag ranges stay apart (2026-12-10: the tiles at 700000 + page x 2000 met the card footers at 700000 +
# a part's tag, and a page with no tiles hid "Control 700000"): every footer, title and card below the tiles, the
# tiles (100 pages) below the Row Editor's tags or above them
def const(f,name):
    t=open(R+'Runtime/'+f,newline='').read().replace('\r','\n')
    return int(re.search(r'^'+name+r'\s*=\s*(\d+)',t,re.M).group(1))
def aconst(f,name):
    t=open(R+'../src/AppBuilder/'+f,newline='').read().replace('\r','\n')
    return int(re.search(r'^'+name+r'\s*=\s*(\d+)',t,re.M).group(1))
maxPart=aconst('Page Parts.incl','_pagePartTagLast')+aconst('Page Parts.incl','_pagePartListOffset')+99
footerTop=const('App Shell.incl','_shellCardFooterOffset')+maxPart
tilesLow=const('Record Tiles.incl','_tilesTagBase')
tilesHigh=tilesLow+const('Record Tiles.incl','_tilesMaxPages')*const('Record Tiles.incl','_tilesTagsPerPage')
rowEd=const('Row Editor.incl','_appRowEditorSave')
ok= footerTop<tilesLow and not( tilesLow<=rowEd<tilesHigh ) and tilesHigh<=1000000
print(('PASS' if ok else 'FAIL')+'  the tiles\' tags (%d-%d) are clear of the cards\' footers (to %d) and the Row Editor (%d)'%(tilesLow,tilesHigh,footerTop,rowEd))
if not ok: failed+=1
# a page with no tiles is never registered: reading its tiles makes no entry, and only made tiles are hidden
rt=open(R+'Runtime/Record Tiles.incl',newline='').read().replace('\r','\n')
body=rt[rt.index('local fn TilesPageLong'):rt.index('end fn',rt.index('local fn TilesPageLong'))]
ok='fn TilesPage(' not in body and 'TilesPageLong( other, @"list" ) != 0' in rt
print(('PASS' if ok else 'FAIL')+'  a page without tiles gets no tiles entry, so no missing tiles view is hidden')
if not ok: failed+=1
# Lite: a page per entity; Professional: a page per entity (no pages designed yet), and the pages designed
RUNS=[('Lite','entities',entity_specs()),('Professional','entities',entity_specs()),('Professional','pages',designed_specs())]
for edition,mode,specs in RUNS:
    files,rulesInApp=EDITIONS[edition]
    E=D+'/'+edition+'-'+mode
    shutil.copytree(G,E)
    pages=generate(specs)
    associations=generate(specs,assoc_lines)
    open(E+'/App Pages.incl','w',newline='').write(pages.replace('\n','\r'))
    open(E+'/App Associations.incl','w',newline='').write(associations.replace('\n','\r'))
    # after a sign-in, everything the page asked for before it (refused: "Sign in first") is asked for again
    login=pages[pages.index('case _appDataLogin'):pages.index('end select',pages.index('case _appDataLogin'))]
    ok=all(c in login for c in ('fn AppPageRequestLookups( gShellCurrentPage )','fn AppDataList( fn AppPageEntity )','fn AppPartsRequest( gShellCurrentPage, fn AppPageEntity )'))
    print(('PASS' if ok else 'FAIL')+'  '+edition+' ('+mode+'): after signing in, the lookups, the records and the associated parts are asked for again')
    if not ok: failed+=1
    # FB needs definition before use: App Associations.incl comes before App Pages.incl in the build, so it uses no
    # global App Pages.incl declares (gAppPartShown, 2026-12-06: "Bad factor in expression")
    def declared(src):
        return set(re.findall(r'^\s*\w+\s+(g[A-Z]\w*)',src[src.index('begin globals'):src.index('end globals')],re.M)) if 'begin globals' in src else set()
    late=sorted(g for g in declared(pages)-declared(associations) if re.search(r'\b'+g+r'\b',associations))
    ok=not late
    print(('PASS' if ok else 'FAIL')+'  '+edition+' ('+mode+'): App Associations.incl uses no global declared after it, in App Pages.incl'+('' if ok else ': '+', '.join(late)))
    if not ok: failed+=1
    # the page action bar (App Shell.incl, author 2026-12-08): every page's, whatever its parts - kept in step with the
    # window's toolbar, each of its buttons handled, Cancel Changes putting the page back
    ok=('fn ShellSetActions( hasPage, hasChange, hasRecord )' in pages and all('case '+b+'\nfn ' in pages for b in ('_shellNewButton','_shellSaveButton','_shellCancelButton','_shellDeleteButton','_shellRefreshButton'))
        and 'void local fn AppPageCancel' in pages and pages.index('void local fn AppPageCancel') < pages.index('case _shellCancelButton'))
    print(('PASS' if ok else 'FAIL')+'  '+edition+' ('+mode+'): the page action bar - New, Delete, Refresh, Cancel Changes, Save - follows the page')
    if not ok: failed+=1
    # the page action bar as the web app's title row (author, 2026-12-11: "match these recent features in the WebApp to
    # features in the Desktop"): Back a left arrow first, the page's icon and title after it; the actions on the right
    shell_now=open(os.path.join(ROOT,'src','Runtime','App Shell.incl'),newline='').read().replace('\r','\n')
    bar=shell_now[shell_now.index('barY = h - _shellHeaderHeight - _shellActionBarHeight'):shell_now.index("// content: the pages' parts go in here")]
    ok=('fn ImageWithSystemSymbolName( @"chevron.backward", @"Back" )' in bar and 'ButtonSetImagePosition( _shellBackButton, NSImageOnly )' in bar
        and bar.index('_shellBackButton') < bar.index('_shellPageIcon') < bar.index('_shellPageTitle') < bar.index('_shellDeleteButton') < bar.index('_shellNewButton') < bar.index('_shellActionNote')
        and bar.index('_shellSaveButton') < bar.index('_shellNewButton')       # placed from the right: Save first, New last
        and 'fn ShellSetPageTitle( index )' in shell_now and '@"symbol":symbolName' in shell_now
        and 'setToolTip:[NSString stringWithFormat:@"Back to %@"' in shell_now and '\\u2039' not in shell_now)
    print(('PASS' if ok else 'FAIL')+'  '+edition+' ('+mode+'): the page action bar: Back an arrow, the page\'s icon and title, New / Delete / Refresh / Cancel / Save on the right (as the web)')
    if not ok: failed+=1
    # a List keeps room for its headings, rows, pager and footer; the window grows to fit the page (2026-12-08: an
    # Invoice's two lines had no room under its tall Form)
    shell=open(os.path.join(ROOT,'src','Runtime','App Shell.incl'),newline='').read().replace('\r','\n')
    m=re.search(r'_shellListMinHeight\s*=\s*(\d+)',shell)
    room=12*2+26+20+28+24+4*24     # padding, title, footer, headings, pager, four rows
    ok=(m is not None and int(m.group(1))>=room and 'void local fn ShellFitPage( need as CGFloat )' in shell
        and 'fn ShellFitPage( fixedH + lists * _shellListMinHeight )' in pages and 'flexH < _shellListMinHeight ) then flexH = _shellListMinHeight' in pages
        and pages.index('fn ShellFitPage(') < pages.index('content = fn ShellContentBounds\nif ( lists > 0 ) then flexH'))
    print(('PASS' if ok else 'FAIL')+'  '+edition+' ('+mode+'): a List has room for its rows (at least %d points); the window grows to fit the page' % room)
    if not ok: failed+=1
    if mode=='entities':
        ok='RecordMap' not in pages+associations and 'void local fn AppPageMapSelect( pageIndex as long, row as long )\nend fn' in pages
        print(('PASS' if ok else 'FAIL')+'  '+edition+' ('+mode+'): no Map part, no map code (Record Map.incl is Professional\'s)')
        if not ok: failed+=1
    if mode=='pages':
        # the navigation lists only the pages designed, not the entities
        navs=re.findall(r'fn ShellAddPage\( @"([^"]*)", @"[^"]*", @\[.*?\], (YES|NO) \)',pages)
        ok=navs==[('Order Entry','YES'),('Customers','NO'),('Customer Map','YES'),('Customers and Map','YES')]
        print(('PASS' if ok else 'FAIL')+'  the navigation bar lists only the pages, and of them the start pages: '+str(navs))
        if not ok: failed+=1
        # PD-1: the link's Open button on the Customer card, among the page's views; followed and Back handled
        checks=[('the Open Customers button is made on its part\'s card, before the page lists its views',
                 0<=pages.find('fn ShellCardLink( _orderEntryCustomerList, 65000, @"Customers", 0,')<pages.find('fn ShellAddPage( @"Order Entry"')
                 and 'fn NumberWithInteger( 65001 ) ], YES )' in pages),
                ('AppPageLinks gives the page\'s links','if ( pageIndex == 0 ) then links = @[ @{ @"tag":@"65000"' in pages),
                ('a link\'s button opens the page, the record on the trail','fn AppPageLinkClicked( tag ) ) then exit fn = YES' in pages and 'MutableArrayAddObject( gAppPageTrail,' in pages and 'fn ShellShowPage( fn StringIntegerValue( fn DictionaryObjectForKey( link, @"page" ) ) )' in pages),
                ('the page opened shows the records the link gives','if ( gAppPageLink != NULL ) then records = fn AppLinkPick( fn AppPageEntity, fn DictionaryObjectForKey( gAppPageLink, @"record" ), gAppPageLink )' in pages),
                ('Back: the page and its record again; the navigation bar clears the trail','case _shellBackButton\nfn AppPageBack' in pages and 'gAppPageKeys = fn DataKept( gAppPageReturnKeys, gAppPageKeys )' in pages and 'if ( gAppPageTrail != NULL ) then MutableArrayRemoveAllObjects( gAppPageTrail )' in pages and 'fn ShellSetBack(' in pages),
                # PD-1b (2026-12-11): a row's link button; Back from the records already read
                ('b: a parent link has its button in the part\'s rows too, wired before the page lists its views',
                 0<=pages.find('fn ShellRowLink( _orderEntryOrder2ListTable, @"linkCustomerID", 65001 )')<pages.find('fn ShellAddPage( @"Order Entry"')),
                ('b: a row\'s button opens the link on its row, that row chosen first',
                 'if ( fn ShellRowLinkTag( tag ) != 0 )\ntableRow = fn ShellRowLinkRow( tag )\ntag = fn ShellRowLinkTag( tag )' in pages
                 and 'fn AppPartTableClicked( gShellCurrentPage, table )' in pages and '@"part":fn NumberWithLong( part ), @"row":fn NumberWithLong( recordRow )' in pages),
                ('b: Back shows the page from the records already read: no list, no lookups, the row chosen again',
                 'gAppPageReturnTo = fn DataKept( last, gAppPageReturnTo )' in pages and 'if ( backEntry != NULL ) then restored = fn AppPageAllRead( pageIndex, entity )' in pages
                 and 'if ( restored == NO ) then fn AppPageRequestLookups( pageIndex )' in pages
                 and 'if ( restored )\nfn AppPageReturnRow( pageIndex, backEntry )   // Back: the row the link was followed from, chosen again\nelse\nfn AppPartsRequest( pageIndex, entity )' in pages
                 and 'local fn AppPageAllRead( pageIndex as long, entity as CFStringRef ) as BOOL' in associations
                 and 'void local fn AppPageReturnRow( pageIndex as long, backEntry as CFDictionaryRef )' in associations)]
        for name,ok in checks:
            print(('PASS' if ok else 'FAIL')+'  PD-1: '+name)
            if not ok: failed+=1
        # PD-1c (2026-12-11): links generically - through a join table, a self-relationship's leader, a navigator on a Detail of a set
        rt=lambda n: open(os.path.join(ROOT,'src','Runtime',n),encoding='utf-8',errors='replace').read().replace('\r','\n')
        links_rt=rt('Page Links.incl'); shell_rt=rt('App Shell.incl')
        model_fb=open(os.path.join(ROOT,'src','AppBuilder','Pages Model.incl'),encoding='utf-8',errors='replace').read().replace('\r','\n')
        checks=[('c: the records a link gives through a join table (Page Links.incl)',
                 'local fn PageLinkThroughRecords( records as CFArrayRef, joinRecords as CFArrayRef, current as CFDictionaryRef, through as CFTypeRef ) as CFArrayRef' in links_rt),
                ('c: one pick for a link: along a relationship, or through its join table',
                 'local fn AppLinkPick( entity as CFStringRef, aRecord as CFDictionaryRef, spec as CFDictionaryRef ) as CFArrayRef' in associations
                 and 'local fn AppJoinTable( spec as CFDictionaryRef ) as CFStringRef' in associations and 'fn PageLinkThroughRecords(' in associations),
                ('c: a page opened through a join table reads the join table\'s rows too',
                 'if ( restored == NO ) then if ( fn AppJoinTable( gAppPageLink ) != NULL ) then fn AppDataList( fn AppJoinTable( gAppPageLink ) )' in pages),
                ('c: an empty key opens nothing, and says so (the leader for a self link)',
                 'local fn AppEmptyKeyMessage(' in pages and 'it is at the top (the leader)' in pages),
                ('c: a Detail of a set has a navigator: its buttons in the shell, its clicks handled',
                 'void local fn ShellCardNavigator(' in shell_rt and 'void local fn ShellCardNavigatorSet(' in shell_rt
                 and 'local fn AppPartNavClicked( tag as long ) as BOOL' in pages and 'if ( fn AppPartNavClicked( tag ) ) then exit fn = YES' in pages),
                ('c: the designer offers a self-relationship (an employee\'s manager, their staff) as any other (Pages Model.incl)',
                 '@"same", NULL, @[], @[], NULL ) )\nend if\n// then a self-relationship' in model_fb
                 and '@"%@ to %@ (whose %@ it is)"' in model_fb)]
        for name,ok in checks:
            print(('PASS' if ok else 'FAIL')+'  PD-1'+name)
            if not ok: failed+=1
        # a Map part (2026-12-11): made over its List, given the records its table is given, its pin follows the record
        # chosen, a pin clicked chooses its record (the driver's through the navigator, a part's through its row)
        checks=[('a Map part\'s map is made over its List, after the page\'s cards are loaded',
                 pages.index('nibview _customerMapCustomerList,') < pages.index('fn RecordMapMake( _customerMapCustomerListTable, _customerMapCustomerList, @"Latitude", @"Longitude", @"Name", @"City", @"" )')
                 and 'fn RecordMapMake( _orderEntryCustomerListTable, _orderEntryCustomerList,' in pages),
                ('...no Grid / Tiles switch on a Map driver','fn RecordTilesBuild( 2,' not in pages),
                ('...the driver\'s records become pins','fn CustomerRecordsToListAt( records, _customerMapCustomerListTable )\n' in pages and 'fn RecordMapRecords( _customerMapCustomerListTable, records )' in pages),
                ('...an associated Map part\'s records too','if ( pageIndex == 0 && partIndex == 1 ) then fn RecordMapRecords( _orderEntryCustomerListTable, records )' in associations),
                ('...the record chosen selects its pin (navigator, row, New), a part\'s row its pin',
                 'void local fn AppPageMapSelect( pageIndex as long, row as long )\nif ( fn AppPageTable( pageIndex ) != 0 ) then fn RecordMapSelect( fn AppPageTable( pageIndex ), row )' in pages
                 and pages.count('fn AppPageMapSelect( gShellCurrentPage,') == 3 and 'fn AppPageMapSelect( pageIndex, row )' in pages
                 and 'fn RecordMapSelect( tag, row )' in associations),
                ('a List with a Map below (same): the List\'s records are the Map\'s pins, the List keeps its tiles',
                 'case 3\nfn CustomerRecordsToListAt( records, _linkedCustomerListTable )\n'+tiles(3) in pages
                 and 'fn RecordMapRecords( _linkedCustomer2ListTable, records )     // every record' in pages
                 and 'fn RecordTilesBuild( 3, _linkedCustomerList )' in pages
                 and 'RecordMapRecords( _linkedCustomer2ListTable' not in associations),
                ('...the row or tile chosen selects its pin; a pin clicked chooses the row, as the navigator would',
                 'if ( pageIndex == 3 ) then fn RecordMapSelect( _linkedCustomer2ListTable, row )' in pages
                 and 'if ( pageIndex == 3 && mapTable == _linkedCustomer2ListTable ) then exit fn = YES' in pages
                 and 'if ( fn AppPageMapIsDriver( pageIndex, mapTable ) )\nfn AppPageGoTo( row )' in pages),
                ('...a pin clicked chooses its record, as its row would','if ( ev == _mapViewDidSelectAnnotationView )\nrow = fn RecordMapClicked( tag )' in pages
                 and 'fn AppPageGoTo( row )        // the record in the List or Tiles, the Form and the navigator\nelse\nfn ShellSelectRow( mapTable, fn ListPagingTableRow( mapTable, row ) )' in pages)]
        for what,ok in checks:
            print(('PASS' if ok else 'FAIL')+'  Map: '+what)
            if not ok: failed+=1
        ok='if ( pageIndex == 0 ) then associations = @[ @{ @"part":@"1"' in associations and 'fn CustomerRecordToFormAt( aRecord, _orderEntryCustomerView )' in associations
        print(('PASS' if ok else 'FAIL')+'  the parts associated with the driver are filled from it')
        if not ok: failed+=1
        # PD-5: the editable parts take part in the page's one Save; the read-only ones are shown, not edited
        checks=[('the grid\'s + and - belong to its part','if ( pageIndex == 0 && tag == _orderEntryOrder2ListRows ) then part = 2' in associations),
                ('an editable Form is read for the Save','if ( pageIndex == 0 && part == 1 ) then aRecord = fn CustomerFormToRecordAt( _orderEntryCustomerView )' in associations),
                ('the editable Forms are editable','if ( pageIndex == 0 ) then fn BindingFormSetEditable( _orderEntryOrderView, YES )' in associations and 'if ( pageIndex == 0 ) then fn BindingFormSetEditable( _orderEntryCustomerView, YES )' in associations),
                ('a read-only driver\'s Form is shown, not edited','if ( pageIndex == 1 ) then fn BindingFormSetEditable( _customersCustomerView, NO )' in associations),
                ('a read-only driver has no New, Save or Delete','if ( pageIndex == 1 ) then editable = NO' in pages and 'if ( pageIndex == 0 ) then editable = NO' not in pages),
                ('Save sends every change in one transaction','fn AppDataSaveAll( fn PageEditsOperations( header, grids, forms ) )' in pages and 'case _appDataSaveAll' in pages),
                ('a cell typed over, a row double-clicked','_tableViewCellTextDidEndEditing' in pages and '_tableViewDoubleAction' in pages),
                # the same record in another layout (an Invoice footer, 2026-12-08): no read of its own, saved in the driver's operation
                ('the Order twice: its records asked for once (the driver\'s)','if ( fn ArrayContainsObject( asked, entity ) == NO )' in associations and 'MutableArrayAddObject( asked, driverEntity )' in associations),
                ('...the footer\'s Form goes with the driver\'s key, marked driver','@"driver":fn NumberWithBool( YES )' in associations and 'if ( driverKeys != NULL ) then MutableDictionarySetObjectForKey( form, driverKeys, @"key" )' in associations),
                ('...a footer changed saves the record, once','if ( gAppPageKeys == NULL || fn AppPageFormChanged || extensionChanged )' in pages),
                # Delete cascades to the rows of the parts that follow as children (2026-12-08), after a warning
                ('Delete: the related rows first, then the record, in one transaction, after a warning (Delete / Cancel)',
                 'void local fn AppPartsCascadeDeletes' in associations and 'fn AppPartsCascadeDeletes( pageIndex, childPart, childEntity, child, operations )' in associations
                 and 'fn AppPartsCascadeDeletes( gShellCurrentPage, 0, fn AppPageEntity, gAppPageRecord, operations )' in pages
                 and 'related rows?", related ), @"The related rows shown on this page are deleted with it' in pages and '@[@"Delete", @"Cancel"]' in pages
                 and pages.index('gAppPageDeleting = YES') < pages.index('fn AppDataSaveAll( operations )')),
                # a foreign key in a grid shows its parent's name and takes a name typed over it (2026-12-08)
                ('a List\'s foreign keys: their lookup rows asked for, once each, and kept',
                 'fn AppPageAskLookups( fn OrderLookups, asked )' in pages and 'if ( fn ArrayContainsObject( asked, lookupEntity ) == NO )' in pages
                 and 'fn ListLookupsSetRows( lookupEntity, records )' in pages),
                ('...a name typed over a foreign key\'s cell finds the key; not found or several: the message, the cell as it was',
                 'found = fn ListLookupFind( fn DictionaryObjectForKey( edits, @"entity" ), column, typed )' in associations
                 and 'if ( fn PageEditsSetCell( edits, row, column, typed ) )' in associations
                 and 'fn ShellSetStatus( fn DictionaryObjectForKey( found, @"message" ) )' in associations),
                # a List's pages and Max rows (2026-12-08): rows on a page mapped to the records, the pager's events first
                ('Lists page: the pager and Max rows handled first; a row on a page is the record\'s row',
                 'if ( fn ListPagingDoDialog( ev, tag ) ) then exit fn = YES' in pages
                 and pages.index('fn ListPagingDoDialog( ev, tag )') < pages.index('fn AppPartRowsClicked( pageIndex, tag')
                 and 'row = fn ListPagingRecordRow( tag, fn TableViewSelectedRow( tag ) )' in pages
                 and 'fn ShellSelectRow( fn AppPageTable( gShellCurrentPage ), fn ListPagingTableRow( fn AppPageTable( gShellCurrentPage ), row ) )' in pages),
                ('...in the parts\' grids too: a row chosen, a cell typed, a row added, deleted, double-clicked',
                 associations.count('fn ListPagingRecordRow(') == 4 and 'fn ShellSelectRow( table, fn ListPagingTableRow( table, row ) )' in associations
                 and associations.count('if ( fn ListPagingSelecting ) then exit fn = YES') == 1),
                ('...done: "Deleted.", the Form starts over; refused: "The record was not deleted."',
                 'fn ShellSetStatus( @"Deleted." )' in pages and '@"The record was not deleted.", message' in pages),
                # a page with the same top entity as the page left (Customer with Orders -> Customer with Service Requests)
                ('a page with the same top entity keeps the record, from the records read, no read of its own',
                 'sameRecord = fn StringIsEqual( entity, gAppPageLastEntity )' in pages and 'fn AppPageChooseRow( cached, NULL )' in pages
                 and pages.index('if ( sameRecord )\nfn AppPageFilterShown') < pages.index('else\nfn AppDataList( entity )\nend if\nif ( restored )\n')),
                # headers, footers and text blocks (2026-12-08)
                ('text blocks: a label at the top and a paragraph at the foot, made before the heights are shared, with their looks',
                 'fixedH = fixedH + fn ShellTextBlock( 400000, @"Order Entry", @"label", @{ @"align":@"center", @"size":@"20" }, content.size.width )' in pages
                 and 'fn ShellTextBlock( 400001, @"Thank you for your order.\\nPrices include \\"tax\\".", @"paragraph", NULL, content.size.width )' in pages
                 and pages.index('fn ShellTextBlock( 400001') < pages.index('flexH = 0')),
                ('...placed in page order: the label above the driver\'s card, the paragraph under the last',
                 pages.index('fn ShellPlaceTextBlock( 400000') < pages.index('fn ShellCard( _orderEntryOrderView')
                 and pages.index('fn ShellCard( _orderEntryOrder3View') < pages.index('fn ShellPlaceTextBlock( 400001')
                 and 'fn NumberWithInteger( 400000 ), fn NumberWithInteger( 400000 + _shellCardTagOffset )' in pages),
                ('a header is the card\'s title, with its look; a footer is a caption, its room kept',
                 'fn ShellCard( _orderEntryOrderView, fn CGRectMake( 0, y, content.size.width, h ), NSViewWidthSizable + NSViewMinYMargin, @"The order" )\nfn ShellCardHeaderLook( _orderEntryOrderView, @{ @"bold":@"1", @"colour":@"accent" } )' in pages
                 and 'fn ShellCardFooter( _orderEntryCustomerList, @"The customer who placed the order", NULL )' in pages
                 and 'h = _orderEntryOrder3ViewHeight + _shellCardPadding * 2 + _shellCardTitleHeight\nh = h + _shellCardFooterHeight\n' in pages
                 and 'fixedH = fixedH + _orderEntryOrder3ViewHeight + _shellCardPadding * 2 + _shellCardTitleHeight\nfixedH = fixedH + _shellCardFooterHeight' in pages)]
        for what,ok in checks:
            print(('PASS' if ok else 'FAIL')+'  PD-5: '+what)
            if not ok: failed+=1
    for f in files:
        shutil.copy(R+'Runtime/'+f,E)
    for f in ['App Globals.glbl','EventHandlers.incl','Menus.incl','Theme.incl']+(['Rules.incl'] if rulesInApp else []):
        shutil.copy(R+'Templates/App/'+f,E)
    if rulesInApp:
        open(E+'/Studio Rules.incl','w',newline='').write('// Studio Rules.incl - the rules kept in the Studio (as Rules Bridge.incl writes it)\r\rvoid local fn DeclareStudioRules\rend fn\r')
    run_ = subprocess.run([sys.executable, os.path.join(HERE,'fblint.py'), '--headers', os.path.join(DOCS,'Toolboxes','Headers'), E], capture_output=True, text=True)
    print(edition+' ('+mode+'): '+run_.stdout.strip())
    if not( run_.returncode == 0 and ' 0 problems' in run_.stdout ): failed+=1
# where to customize (author, 2026-12-11: "make sure the designer knows where to customize the app with COMMENTS in the
# CODE once they complete the initial design"): every regenerated file says so and points to the files that are yours;
# every file that is yours marks its places with CUSTOMIZE:
def src_of(name): return open(os.path.join(ROOT,'src','AppBuilder',name),newline='').read().replace('\r','\n')
regenerated={'App Pages.incl':gen[gen.index('local fn AppPagesSource'):],'App Associations.incl':assoc_body,'<Entity> Binding.incl':src_of('Binding Generator.incl'),
             'Model Tags.incl':src_of('XIB Generator.incl'),'<project>.main':gen[gen.index('local fn AppMainProgram('):]}
missing=[n for n,s in regenerated.items() if 'search the project for CUSTOMIZE:' not in s and 'search the project for CUSTOMIZE: to find' not in s]
print(('PASS' if not missing else 'FAIL')+'  customize: every regenerated file points to the files that are yours (CUSTOMIZE:) '+str(missing))
if missing: failed+=1
yours={f:open(os.path.join(ROOT,'src','Templates','App',f),newline='').read().replace('\r','\n') for f in ('App Globals.glbl','EventHandlers.incl','Menus.incl','Theme.incl','Rules.incl')}
yours['Windows.incl']=gen[gen.index('local fn AppWindowsSource'):gen.index('end fn = s',gen.index('local fn AppWindowsSource'))]
unmarked=[f for f,s in yours.items() if not ('created once, then' in s.replace('\n *  ',' ').replace('  ',' ') or 'created once, then yours' in s) or s.count('CUSTOMIZE:')<2]
print(('PASS' if not unmarked else 'FAIL')+'  customize: every file that is yours says so and marks its places (CUSTOMIZE:) '+str(unmarked))
if unmarked: failed+=1
# a person's title beside the name (author, 2026-12-11: "Employee should have title or role that says who that person
# is"): one function, Display Formats.incl DisplayLookupName (pages_reference.py lookup_name), wherever a lookup shows a name
rt=lambda f:open(os.path.join(ROOT,'src','Runtime',f),newline='').read().replace('\r','\n')
df=rt('Display Formats.incl')
port=df[df.index('local fn DisplayLookupName'):] if 'local fn DisplayLookupName' in df else ''
ok=all(k in port for k in ('@"firstname"','@"lastname"','@"givenname"','@"surname"','@"familyname"','@[ @"title", @"jobtitle", @"role", @"position" ]','@"%@ - %@"'))
used={'List Lookups.incl (cell, matches, exact, names)':rt('List Lookups.incl').count('fn DisplayLookupName(')>=4,
      'Binding Support.incl (popup items)':'title = fn DisplayLookupName( aRecord, displayName )' in rt('Binding Support.incl'),
      'Auto Complete.incl (~name)':'fn DisplayLookupName( aRecord, displayName ), @"~name"' in rt('Auto Complete.incl') and 'keyName, @"~name" )' in rt('Auto Complete.incl'),
      'Web App Pages.incl (choices, name alone found)':'@"title" : fn DisplayLookupName( aRecord, display )' in rt('Web App Pages.incl') and 'DictionaryObjectForKey( choice, @"name" )' in rt('Web App Pages.incl')}
bad=[k for k,v in used.items() if not v]
print(('PASS' if ok and not bad else 'FAIL')+'  a person\'s title beside the name: DisplayLookupName as the reference, used by every lookup '+str(bad))
if not ok or bad: failed+=1
print('check_app_pages: %d failed' % failed)
shutil.rmtree(D)
sys.exit(0 if failed==0 else 1)
