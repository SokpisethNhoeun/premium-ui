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
# Normalize only common catalog spelling differences; no invented semantic matches.
STOPWORDS = {"a", "an", "the", "and", "or", "with", "for", "to", "of", "in", "on"}
GENERIC_SELECT = {"select", "input", "dropdown", "single", "bounded", "reusable", "choice", "primitive", "shared"}
def normalize(s):
    s = s.lower().replace('datatable', 'data table')
    s = re.sub(r'\bmulti[- ]?select\b', 'multiple select', s)
    s = re.sub(r'\b(grouped|groups)\b', 'group', s)
    return ' '.join(re.findall(r'[a-z0-9]+',s))

def words(value):
    return set(normalize(value).split()) - STOPWORDS

def evidence(item):
    return words(' '.join([item['id'],item['title'],item.get('family',''),item.get('description','')]))

def requirement_match(item, phrase):
    needed = words(phrase)
    return bool(needed) and needed.issubset(evidence(item))

def score(item,query):
    if query.lower().strip()==item['id']:return 10000
    q=normalize(query)
    terms=words(query)
    if not terms:return 0
    expansions=[normalize(v) for k,vs in ALIASES.items() if normalize(k)==q for v in vs]
    title=normalize(item['title']); fam=normalize(item.get('family','')); id=normalize(item['id']); desc=normalize(item.get('description',''))
    weights=[(title,9),(fam,6),(id,5),(desc,2)]
    points=sum(w*len(terms & set(s.split())) for s,w in weights)
    if q==title or q==fam:points+=30
    if q in title or q in fam:points+=16
    for e in expansions:
        if e==title or e==fam or e==id:points+=22
        elif e in title or e in fam or e in id:points+=12
    # A reusable single-choice primitive is a useful candidate for a generic
    # select, not a proxy for multi-select, clear, avatar, search, or other needs.
    if (points and item['kind']=='primitive' and terms <= GENERIC_SELECT
            and terms & {'select','dropdown'}):
        points+=35
    # Specific requirements in an individual title deserve more weight than
    # the same generic family name or a long overview's description.
    specific=terms - words(fam) - {'input','component','block','ui','web'}
    title_hits=words(title) & specific
    if specific and specific <= words(title) and item['kind'] != 'component-family':
        points+=18
    elif item['kind'] != 'component-family':
        points+=4*len(title_hits)
    if not points:return 0
    # No false exact match: unrelated individual matches should not outrank a complete concept.
    available=set((title+' '+fam+' '+id+' '+desc).split())
    if len(terms)>1 and not terms.issubset(available) and not expansions:points*=0.4
    if item.get('metadata')=='gallery':points+=1
    return points
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='+');p.add_argument('--limit',type=int,default=8)
    p.add_argument('--kind',action='append',help='Restrict to any selected catalog kind')
    p.add_argument('--family',action='append',help='Restrict to any exact normalized catalog family; repeat as needed')
    p.add_argument('--require',action='append',default=[],help='Require all words of this metadata phrase; repeat for multiple requirements (not behavior proof)')
    p.add_argument('--exclude',action='append',default=[],help='Exclude items containing all words of this metadata phrase; repeat as needed')
    p.add_argument('--index',type=Path,default=Path(__file__).resolve().parents[1]/'references'/'premium-ui-index.json')
    p.add_argument('--json',action='store_true')
    a=p.parse_args();query=' '.join(a.query); doc=json.loads(a.index.read_text())
    if a.limit<1: p.error('--limit must be positive')
    families={normalize(f) for f in a.family or []}
    items=[i for i in doc['items'] if (not a.kind or i['kind'] in a.kind)
           and (not families or normalize(i.get('family','')) in families)
           and all(requirement_match(i, phrase) for phrase in a.require)
           and not any(requirement_match(i, phrase) for phrase in a.exclude)]
    matches=sorted(((score(i,query),i) for i in items),key=lambda t:(-t[0],t[1]['id']))
    found=[i for s,i in matches if s>0][:a.limit]
    if a.json:print(json.dumps(found,ensure_ascii=False,indent=2))
    elif not found:print('No catalog match found with these metadata filters. Widen filters, try related families/synonyms and inspect the current public gallery before deciding a fallback is necessary.')
    else:
        print(f"Premium UI catalog {doc['source']['version']} (shortlist, not an automatic component choice or compatibility proof):")
        for i in found:
            print(f"- {i['id']} [{i['kind']}] — {i['title']}")
            if i.get('description'):print(f"  {i['description']}")
            matched=words(query) & evidence(i)
            unmatched=words(query) - matched
            print("  Query terms matched: "+(", ".join(sorted(matched)) or "none (alias match)"))
            if unmatched:print("  Inspect unconfirmed terms: "+", ".join(sorted(unmatched)))
            if i.get('preview'):print(f"  {doc['source']['gallery'].rstrip('/')}/{i['preview']}")
            if i.get('dependencies'): print('  Dependencies: '+', '.join(i['dependencies']))
    return 0
if __name__=='__main__':main()
