#!/usr/bin/env python3
"""Search pinned Premium UI metadata; candidates are not component selections."""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path
STOPWORDS={"a","an","the","and","or","with","for","to","of","in","on","i","need","build","create","using","show","please","design","want","web","ui","component","block"}
NORMALIZE={
'choices':'choice','cards':'card','rows':'row','columns':'column','buttons':'button','options':'option','avatars':'avatar','inputs':'input','fields':'field','forms':'form','uploads':'upload','files':'file','tables':'table','charts':'chart','metrics':'metric','bars':'bar','sources':'source','stats':'statistics','groups':'group','grouped':'group','plans':'plan','orders':'order','sales':'sale','pages':'page','menus':'menu','submenus':'submenu','notifications':'notification','filters':'filter','errors':'error','images':'image','accounts':'account','widgets':'widget','products':'product','examples':'example','dates':'date','times':'time','actions':'action','tasks':'task','steps':'step','layouts':'layout','dialogs':'dialog','messages':'message','citations':'citation','ratings':'rating','tabs':'tab','links':'link','icons':'icon','sections':'section','tooltips':'tooltip','lists':'list','items':'item','tags':'tag','badges':'badge','events':'event','appointments':'appointment','screens':'screen','calendar':'calendar','sorting':'sort','sortable':'sort','draggable':'drag','dragging':'drag','validation':'validate','validating':'validate','verification':'verify','verifying':'verify','verified':'verify','collapsible':'collapse','collapsing':'collapse','loading':'load','uploading':'upload','editing':'edit','filtering':'filter','grouping':'group','paging':'page','pagination':'pagination','searchable':'search','searching':'search','registration':'register','signup':'register','login':'login','visibility':'visibility','annual':'yearly','year':'yearly','administration':'admin','administrative':'admin'}
def normalize(s):
 s=s.lower().replace('datatable','data table');s=re.sub(r'\bmulti[- ]?select\b','multiple select',s)
 return ' '.join(NORMALIZE.get(w,w) for w in re.findall(r'[a-z0-9]+',s))
def words(s): return set(normalize(s).split())-STOPWORDS
# Narrow phrase-level alternatives; alternatives suggest search directions only.
ALIASES={
 'dropdown select':['select','shared select'],'select input':['select','shared select'],'date input':['date picker','calendar'],
 'date range':['range date picker','calendar'],'toast':['notification','sileo','sonner'],'login':['sign in'],'sign up':['register','create account'],
 'admin shell':['application shell','dashboard shell'],'dashboard':['application shell','dashboard shell'],'data grid':['data table'],
 'pricing':['pricing component','plan'],'ai chat':['ai assistant','chat workspace','message'],'file upload':['attachment','drop zone'],
 'kpi':['statistics','metric'],'modal':['dialog','sheet'],'notification':['toast','sileo','sonner'],'email verification':['verify email'],
 'voice chat':['voice conversation','composer voice'],'radio card':['radio group'],'loading state':['loading','busy','spinner'],
 'password visibility':['password','show password'],'hero landing page':['hero section','landing page'],'chart':['plot'],
 'csv':['export'],'user profile':['account settings'],'nested menu':['submenu','navigation menu'],
 'sso':['single sign on'],'otp':['verification code'],'faceted':['filter'], 'stacked bar':['stacked column'],'sidebar collapse':['collapsible rail']}
GENERIC_PRIMITIVE_TERMS={"input","dropdown","single","bounded","reusable","choice","primitive","shared","basic","default","control"}
class Search:
 def __init__(self,items):
  self.docs=[]; self.df=Counter(); self.items=items
  for i in items:
   fields=[words(i[k] if k in i else '') for k in ('title','family','id','description')]
   terms=set().union(*fields);self.df.update(terms); self.docs.append(fields)
  self.n=len(items)
 def weight(self,t):
  # bounded document frequency not overfitting out-of-vocabulary terms
  return min(7.5,1+math.log((self.n+1)/(self.df[t]+1)))
 def query(self,q):
  qn=normalize(q);terms=words(q)
  alternatives=[]
  for trigger, aliases in ALIASES.items():
   norm=normalize(trigger)
   if re.search(r'(?<!\w)'+re.escape(norm)+r'(?!\w)',qn):
    alternatives.extend(words(a) for a in aliases)
  anchors=[]
  for i,f in zip(self.items,self.docs):
   if i['kind']=='component-family':
    fam=f[1]
    if fam and fam <= terms: anchors.append(fam)
  anchors=[x for x in anchors if not any(x<z for z in anchors)]
  return terms, alternatives, anchors
 def rank(self,q):
  terms,aliases,anchors=self.query(q)
  first=next((w for w in normalize(q).split() if w in terms),None)
  result=[]
  for i,(title,fam,id,desc) in zip(self.items,self.docs):
   if q.lower().strip()==i['id']:result.append((10000,i));continue
   if not terms:continue
   direct=title|id|desc;available=direct|fam;hit=terms&available
   alias_hits=[a for a in aliases if a and a<=available]
   if not hit and not alias_hits:continue
   # Weights are the strongest field only; avoid repeated family labels winning.
   p=sum(self.weight(t)*(1.18 if t in title else .95 if t in id else .78 if t in desc else .3) for t in hit)
   # The leading capability term and complete title token coverage are navigation hints.
   if first and normalize(i['id']).split()[0]==first:p+=1.25*self.weight(first)
   if len(terms)>1 and terms <= title:p+=1.0
   # Phrase alias evidence is additive and discounted, never a literal match.
   if alias_hits:
    p+=max(sum(self.weight(t)*.42 for t in a) for a in alias_hits)
   if anchors and any(a<=fam|id for a in anchors):p+=1.6
   # Exact phrase equality rewards family discovery. Avoid long overview text matching.
   if terms==title or terms==fam:p+=2.0
   if terms<=title:p+=1.4
   weight=sum(self.weight(t) for t in terms)
   covered=sum(self.weight(t)*(1 if t in direct else .35) for t in hit)
   coverage=covered/weight
   # Unmatched terms matter, but incomplete rows remain candidates for inspection.
   p*=.5+.5*coverage
   if item_is_generic_primitive(i,terms):p+=7
   if i.get('metadata')=='gallery':p+=.08
   result.append((p,i))
  return sorted(result,key=lambda t:(-t[0],t[1]['id']))
def item_is_generic_primitive(item, terms):
    # Discovery preference only for generic requests naming this actual
    # primitive's family. A specific feature must compete on metadata evidence.
    family = words(item.get('family', ''))
    return (item['kind'] == 'primitive' and bool(family) and family <= terms
            and (terms - family) <= GENERIC_PRIMITIVE_TERMS)


def direct_evidence(item):
    """Only individual item fields count as requirement evidence, not family labels."""
    return words(' '.join(item.get(k, '') for k in ('title', 'id', 'description')))


def requirement_match(item, phrase):
    needed = words(phrase)
    return bool(needed) and needed.issubset(direct_evidence(item))


def match_details(item, query, search):
    terms, aliases, _ = search.query(query)
    direct = direct_evidence(item)
    family = words(item.get('family', ''))
    matched = terms & direct
    family_only = (terms - direct) & family
    alias_hits = [' '.join(sorted(alias)) for alias in aliases if alias and alias <= direct]
    exact = query.lower().strip() == item['id']
    if exact:
        quality = 'exact-id'
    elif terms and terms <= direct:
        quality = 'complete-literal'
    elif matched:
        quality = 'partial-literal'
    elif alias_hits:
        quality = 'alias-only'
    else:
        quality = 'family-only'
    return {
        'quality': quality,
        'matched': sorted(matched),
        'family_only': sorted(family_only),
        'unconfirmed': sorted(terms - matched),
        'unknown_to_catalog': sorted(terms - search.df.keys()),
        'alias_hints': sorted(set(alias_hits)),
        'warning': 'Metadata evidence only; verify actual component code, APIs, and behavior.',
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('query', nargs='*')
    p.add_argument('--group', action='append', help='Restrict to one or more exact capability-map task groups')
    p.add_argument('--list-groups', action='store_true', help='List all capability-map groups with canonical counts')
    p.add_argument('--map', type=Path, default=Path(__file__).resolve().parents[1]/'references'/'catalog-capability-map.json')
    p.add_argument('--limit', type=int, default=8)
    p.add_argument('--kind', action='append', help='Restrict to any selected catalog kind')
    p.add_argument('--family', action='append', help='Restrict to an exact normalized catalog family; repeat as needed')
    p.add_argument('--require', action='append', default=[], help='Require words in individual item title, ID or description (not family labels or behavior proof)')
    p.add_argument('--exclude', action='append', default=[], help='Exclude items containing all words of this metadata phrase; repeat as needed')
    p.add_argument('--index', type=Path, default=Path(__file__).resolve().parents[1]/'references'/'premium-ui-index.json')
    p.add_argument('--json', action='store_true')
    a = p.parse_args()
    query = ' '.join(a.query)
    non_ascii_letters = any(c.isalpha() and not c.isascii() for c in query)
    language_warning = 'Catalog lookup metadata is English; translate all non-English mandatory behavior into explicit English query and require terms before interpreting matches or gaps.'
    doc = json.loads(a.index.read_text())
    group_ids = None
    if a.group or a.list_groups:
        mapping = json.loads(a.map.read_text())
        if mapping["version"] != doc["source"]["version"] or mapping["archive_sha256"] != doc["source"]["sha256"]:
            p.error("capability map does not match the indexed release")
        stats = Counter()
        by_group = {}
        for group in mapping["groups"]:
            label = group["audit_group"]
            stats[label] += group["count"]
            by_group.setdefault(normalize(label), set()).update(group["install_ids"])
        if a.list_groups:
            print(json.dumps(dict(sorted(stats.items())), indent=2) if a.json else "\n".join(f"{label} ({count})" for label,count in sorted(stats.items())))
            return 0
        group_ids = set()
        for group in a.group:
            key = normalize(group)
            if key not in by_group:
                p.error("unknown capability group; use --list-groups")
            group_ids.update(by_group[key])
    if not query:
        p.error("provide a requirement query or --list-groups")
    if a.limit < 1:
        p.error('--limit must be positive')
    families = {normalize(f) for f in a.family or []}
    # Frequency weights and unknown-term reporting use the whole catalog, so
    # filters don't artificially change the meaning of a term.
    search = Search(doc['items'])
    ranked = search.rank(query)
    found = []
    for _, i in ranked:
        if ((group_ids is not None and i['id'] not in group_ids)
                or (a.kind and i['kind'] not in a.kind)
                or (families and normalize(i.get('family', '')) not in families)
                or not all(requirement_match(i, phrase) for phrase in a.require)
                or any(requirement_match(i, phrase) for phrase in a.exclude)):
            continue
        details = match_details(i, query, search)
        if non_ascii_letters:
            details['language_warning'] = language_warning
        found.append({**i, 'match': details})
        if len(found) == a.limit:
            break
    if non_ascii_letters and not a.json:
        print(language_warning)
    if a.json:
        if non_ascii_letters and not found:
            import sys
            print(language_warning, file=sys.stderr)
        print(json.dumps(found, ensure_ascii=False, indent=2))
    elif not found:
        print('No catalog match found with these metadata filters. Widen filters, try related families/synonyms and inspect the current public gallery before deciding a fallback is necessary.')
    else:
        print(f"Premium UI catalog {doc['source']['version']} (shortlist, not an automatic component choice or compatibility proof):")
        if not any(i['match']['quality'] in {'exact-id', 'complete-literal'} for i in found):
            print('Only incomplete metadata matches: no listed item confirms every query term. Inspect related families or the live catalog before concluding that a fallback is necessary.')
        unknown = found[0]['match']['unknown_to_catalog']
        if unknown:
            print('Query terms absent from this pinned catalog metadata: '+', '.join(unknown))
        for i in found:
            m = i['match']
            print(f"- {i['id']} [{i['kind']}; {m['quality']}; {i.get('metadata', 'unknown')} metadata] — {i['title']}")
            if i.get('description'):
                print(f"  {i['description']}")
            print("  Query terms matched: "+(", ".join(m['matched']) or "none"))
            if m['family_only']:
                print("  Family-label hints only (not variant evidence): "+", ".join(m['family_only']))
            if m['alias_hints']:
                print("  Related search hints (not literal requirement evidence): "+", ".join(m['alias_hints']))
            if m['unconfirmed']:
                print("  Inspect unconfirmed terms: "+", ".join(m['unconfirmed']))
            if i.get('preview'):
                print(f"  {doc['source']['gallery'].rstrip('/')}/{i['preview']}")
            if i.get('dependencies'):
                print('  Registry dependency hints: '+', '.join(i['dependencies']))
    return 0


if __name__ == '__main__':
    main()
