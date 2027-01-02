#!/usr/bin/env python3
"""Search the pinned metadata catalog by a required UI capability; never installs code."""
import argparse
import json
import re
from pathlib import Path

ALIASES = {
    "dropdown select": ["select", "shared select"],
    "select input": ["select", "shared select"],
    "date input": ["date and time picker", "calendar"],
    "date range": ["date and time picker", "calendar"],
    "toast": ["sileo", "notification", "feedback"],
    "dashboard": ["application shell", "dashboard shell", "statistics", "chart"],
    "admin shell": ["application shell", "dashboard sidebar", "dashboard shell"],
    "data grid": ["data table", "datatable"],
    "table": ["data table", "datatable"],
    "login": ["login page", "sign in"],
    "signup": ["register", "create account"],
    "sign up": ["register", "create account"],
    "pricing": ["pricing component", "plan"],
    "ai chat": ["ai assistant", "chat workspace", "message"],
    "file upload": ["file upload", "attachment"],
    "kpi": ["statistics", "metric"],
    "modal": ["dialog", "alert dialog", "sheet"],
    "notification": ["toast", "sileo", "alert"],
}
def normalize(s):
    return ' '.join(re.findall(r'[a-z0-9]+',s.lower().replace('datatable','data table')))
def score(item,query):
    if query.lower().strip()==item['id']:return 10000
    q=normalize(query)
    terms=set(q.split())
    expansions=[normalize(v) for k,vs in ALIASES.items() if normalize(k)==q for v in vs]
    title=normalize(item['title']); fam=normalize(item.get('family','')); id=normalize(item['id']); desc=normalize(item.get('description',''))
    weights=[(title,7),(fam,6),(id,5),(desc,2)]
    points=sum(w*len(terms & set(s.split())) for s,w in weights)
    if q==title or q==fam:points+=30
    if q in title or q in fam:points+=16
    for e in expansions:
        if e==title or e==fam or e==id:points+=22
        elif e in title or e in fam or e in id:points+=12
    if points and item['kind']=='primitive' and any(word in q.split() for word in ['select','dropdown']):points+=35
    if not points:return 0
    # No false exact match: unrelated individual matches should not outrank a complete concept.
    available=set((title+' '+fam+' '+id+' '+desc).split())
    if len(terms)>1 and not terms.issubset(available) and not expansions:points*=0.4
    if item.get('metadata')=='gallery':points+=1
    return points
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='+');p.add_argument('--limit',type=int,default=8)
    p.add_argument('--kind',action='append');p.add_argument('--index',type=Path,default=Path(__file__).resolve().parents[1]/'references'/'premium-ui-index.json');p.add_argument('--json',action='store_true')
    a=p.parse_args();query=' '.join(a.query); doc=json.loads(a.index.read_text())
    if a.limit<1: p.error('--limit must be positive')
    items=[i for i in doc['items'] if not a.kind or i['kind'] in a.kind]
    matches=sorted(((score(i,query),i) for i in items),key=lambda t:(-t[0],t[1]['id']))
    found=[i for s,i in matches if s>0][:a.limit]
    if a.json:print(json.dumps(found,ensure_ascii=False,indent=2))
    elif not found:print('No catalog match found. Try synonyms/current public gallery before deciding a fallback is necessary.')
    else:
        print(f"Premium UI catalog {doc['source']['version']} (candidate matches, not compatibility proof):")
        for i in found:
            print(f"- {i['id']} [{i['kind']}] — {i['title']}")
            if i.get('description'):print(f"  {i['description']}")
            if i.get('preview'):print(f"  {doc['source']['gallery'].rstrip('/')}/{i['preview']}")
            if i.get('dependencies'): print('  Dependencies: '+', '.join(i['dependencies']))
    return 0
if __name__=='__main__':main()
