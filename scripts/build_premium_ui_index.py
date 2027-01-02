#!/usr/bin/env python3
"""Generate metadata-only pinned Premium UI catalog from the publicly served CLI and gallery.
Usage: python build_index.py --version 0.1.27 --output catalog.json
The archive is authoritative for install IDs; the gallery is supplemental title/description metadata.
No JavaScript is executed and no component code is copied into the output."""
import argparse, concurrent.futures, hashlib, json, re, tarfile, urllib.request, urllib.parse
from io import BytesIO
from pathlib import Path
from collections import Counter
BASE='https://premiumui.shop/'
def fetch(url):
    with urllib.request.urlopen(url, timeout=25) as response: return response.read()
def json_member(tar,name):
    return json.load(tar.extractfile('package/'+name))
# Minified descriptor strings use backticks, with JS-escaped characters occasionally.
STR=r'([^`]*(?:\\.`?[^`]*)*)' # use a simple literal parser below instead
LIT=r'`((?:\\.|[^`\\])*)`'
def lit(v):
    return v.replace(r'\`','`').replace(r'\n',' ').replace(r'\r',' ').replace(r'\t',' ').replace(r'\\','\\')
def abbreviated_block_module(path, candidate_stems):
    """Match official combined/numbered chunks without guessing install IDs."""
    stem=re.sub(r'-[A-Za-z0-9_-]{8}\.js$','',Path(path).name)
    roots={value.split('-')[0] for value in candidate_stems if len(value.split('-')[0])>=4}
    return any(re.match(re.escape(root)+r'\d',stem) for root in roots)

def parse_gallery_descriptors(source):
    # Layout descriptors can include defaultSize between slug/family and title.
    rx=re.compile(r'slug:'+LIT+r',(?:family:'+LIT+r',)?(defaultSize:'+LIT+r',)?title:'+LIT+r'(?:,description:'+LIT+r')?')
    return [(lit(g[0]),lit(g[1]) if g[1] else '',lit(g[4]),lit(g[5]) if g[5] else '',bool(g[2]))
            for g in rx.findall(source)]

def main():
    p=argparse.ArgumentParser();p.add_argument('--version',required=True);p.add_argument('--output',default='catalog.json');p.add_argument('--archive',type=Path);p.add_argument('--statistics-atlas',type=Path);p.add_argument('--cache-dir',type=Path,default=Path('gallery-cache'));a=p.parse_args()
    archive_url=BASE+'cli/premium-ui-'+a.version+'.tgz'
    archive=a.archive.read_bytes() if a.archive else fetch(archive_url)
    with tarfile.open(fileobj=BytesIO(archive),mode='r:gz') as tar:
        manifest=json_member(tar,'package.json'); registry=json_member(tar,'dist/registry.json')['registry']; assistant=json_member(tar,'dist/assistant.json')['entries']
    assert manifest['version']==a.version and not(set(registry)&set(assistant))
    html=fetch(BASE).decode()
    files=list(dict.fromkeys(re.findall(r'(?:href|src)="(/assets/[^"]+\.js)"',html)))
    idx=next(x for x in files if re.search(r'/index-[^/]+\.js$',x)); a.cache_dir.mkdir(exist_ok=True)
    def cached(path):
        f=a.cache_dir/Path(path).name
        if f.exists():return f.read_text()
        s=fetch(urllib.parse.urljoin(BASE,path)).decode(); f.write_text(s);return s
    index=cached(idx)
    # The public gallery creates the AI detail IDs from its explicit element-key list:
    # key -> 'ai-' + key.replace('/', '--'), with a title from that same key.
    ai_keys={}
    match=re.search(r'Object\.fromEntries\(`([^`]+)`\.split\(`\.`\)\.map\(e=>\[`ai-`',index)
    if match:
        for key in match[1].split('.'):
            ai_keys['ai-'+key.replace('/','--',1)]=key
    family_re=re.compile(r'\{"name":"[^"]+","group":"[^"]+","description":.*?,"acceptance":.*?\}')
    family={}
    def slug(s):return re.sub('[^a-z0-9-]','',s.lower().replace(' ','-'))
    for m in family_re.finditer(index):
        try:d=json.loads(m.group())
        except ValueError:continue
        if set(d)>={'name','description','group'}: family[slug(d['name'])]=d
    # Public gallery descriptors normally appear in dedicated variant/block modules. Include all public preload paths
    # rather than guessing names. Gallery failure does not remove verified install IDs.
    metadata={}; errors=[]
    # variant and block chunks plus files whose basename is related to an actual catalog ID
    candidates=set(re.sub(r'-\d+$','',k) for k in registry)
    def relevant(x):
        stem=re.sub(r'-[A-Za-z0-9_-]{8}\.js$','',Path(x).name)
        return x==idx or '-variants' in stem or stem in candidates or any(k.startswith(stem+'-') or stem.startswith(k+'-') for k in candidates if len(stem)>4) or any(w in stem for w in ['table','auth','statistics','assistant','catalog','application','blocks','about','bento','contact','commerce','marketing','layout','chart','schedule','product','onboarding','waitlist','error','banner','category','compare','gallery','checkout','workflow','chat','footer','b3','b4','b5','ai-'])
    # Some official chunks combine abbreviated families and numeric ranges
    # (e.g. family07-10 or family21-other07), not full install-ID stems.
    targets=[x for x in files if relevant(x) or abbreviated_block_module(x,candidates)]
    def collect(path):
        return path,parse_gallery_descriptors(cached(path))
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        future={ex.submit(collect,path):path for path in targets}
        for f in concurrent.futures.as_completed(future):
            try:path,rows=f.result()
            except Exception as e:errors.append(future[f]+': '+str(e));continue
            for id,fam,title,desc,has_default_size in rows:
                if id in registry and (id not in metadata or desc):
                    metadata[id]=(fam,title,desc,has_default_size or not relevant(path),path)
    atlas_path=a.statistics_atlas or Path(__file__).resolve().parents[1]/'references'/'statistics-reference-atlas.md'
    atlas={}
    if atlas_path.exists():
        for m in re.finditer(r'^\| \[(\d{2})\]\([^\n]+?\) \| (.*?) \| .*? \| (.*?) \|$',atlas_path.read_text(),re.M):
            atlas[int(m[1])]=(m[2],m[3])
    out=[]
    for id,item in [*registry.items(),*assistant.items()]:
        title=desc='';fam=''; route=None
        if id in assistant:
            kind='ai-demo'; title=id[3:].replace('--',' — ').replace('-',' ').title()
            if id in ai_keys:
                title=ai_keys[id].replace('-',' ').replace('/',' / ',1).title();route='#'+id
        elif item.get('primitive'):
            kind='primitive';fam='Select'; title='SharedSelect';desc='Reusable prop-bearing bounded select accepting option/optgroup children.'
        elif id.startswith('statistics-component-'):
            kind='statistics-demo';fam='Statistics';num=int(id.rsplit('-',1)[1]);title=f'Statistics {num:02}';route=f'#statistics-{num}'
            if num in atlas: title=atlas[num][0];desc=atlas[num][1]
        elif id in family:
            kind='component-family';d=family[id];title=fam=d['name'];desc=d['description'];route='#'+id
        elif id in metadata:
            fam,title,desc,source_only,module=metadata[id]
            kind='component-variant' if fam else 'block-demo'
            if not fam:fam=re.sub(r'-\d+$','',id).replace('-',' ').title()
            if id.startswith('premium-'): kind='premium-original-demo'
            route='#'+id
        else:
            # Registry IDs remain exact, but labels/classification inferred from identifier when gallery metadata unavailable.
            prefix=re.sub(r'-\d+$','',id); d=family.get(prefix)
            kind='component-variant' if d else ('premium-original-demo' if id.startswith('premium-') else 'block-demo')
            fam=d['name'] if d else prefix.replace('-',' ').title()
            title=id.replace('-',' ').title()
        row={'id':id,'kind':kind,'title':title,'family':fam,'metadata':'gallery' if id in metadata or id in family or id in ai_keys else ('documented' if kind=='primitive' else ('skill-atlas' if kind=='statistics-demo' and num in atlas else 'identifier'))}
        if id in metadata and metadata[id][3]:
            row['metadata_source']=BASE.rstrip('/')+metadata[id][4]
        if desc:row['description']=desc
        if route:row['preview']=route
        if item.get('dependencies'):row['dependencies']=[d for d in item['dependencies'] if d!='cn']
        out.append(row)
    assert set(x['id'] for x in out)==set(registry)|set(assistant) and len(out)==len(registry)+len(assistant)
    result={'source':{'archive':archive_url,'version':a.version,'sha256':hashlib.sha256(archive).hexdigest(),'gallery':BASE,'gallery_entry':idx,'gallery_metadata_matches':len(metadata),'ai_gallery_matches':len(set(ai_keys)&set(assistant)),'gallery_modules_read':len(targets)-len(errors),'gallery_modules_failed':len(errors),'warning':'Metadata reflects current public gallery intersected with pinned installer IDs. Identifier-derived names are not verified descriptions or routes; gallery descriptor labels and canonical links do not constitute live behavior verification; inspect actual code before use. Atlas entries describe public skill reference anatomy, not a live first-party fidelity test. Dependencies are observed registry import hints (omit internal cn), not an installation plan. All entries except standalone primitive are examples; adapt to host and remove fixture data.'},'counts':dict(Counter(row['kind'] for row in out)),'items':sorted(out,key=lambda x:x['id'])}
    # Keep one entry per line so incremental catalog updates remain reviewable.
    compact=lambda value: json.dumps(value,ensure_ascii=False,separators=(',',':'))
    lines=['{','  "source": '+compact(result['source'])+',','  "counts": '+compact(result['counts'])+',','  "items": [']
    lines.extend('    '+compact(row)+(',' if n < len(result['items'])-1 else '') for n,row in enumerate(result['items']))
    lines.extend(['  ]','}'])
    Path(a.output).write_text('\n'.join(lines)+'\n')
    print('families',len(family),'metadata',len(metadata),'targets',len(targets),'errors',len(errors),'count',len(out),result['counts'])
    if errors:print('\n'.join(errors[:10]))
if __name__=='__main__':main()
