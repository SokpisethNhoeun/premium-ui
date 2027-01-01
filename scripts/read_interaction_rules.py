#!/usr/bin/env python3
"""Print selected complete interaction rules without loading the whole reference.

Defaults to this skill's references/interaction-quality.md. List exact task groups,
select a task or one/more rule names, get optional ranked query suggestions, or validate references after adding a rule.
This is a navigation helper, not overall acceptance or instruction execution.
"""
import argparse
from collections import Counter
import math
import re
from pathlib import Path

RULE = re.compile(r"^[-*] \*\*(.+?):\*\*")
HEADING = re.compile(r"^### (.+?)\s*$")

def parse(text):
    rules = {}
    groups = {}
    current = None
    heading_mode = False
    index_open = True
    def begin(name, line, heading):
        nonlocal current, heading_mode, index_open
        if name in rules:
            raise ValueError("Duplicate rule: " + name)
        rules[name] = [line]
        current, heading_mode, index_open = name, heading, False
    for line in text.splitlines():
        heading = HEADING.match(line)
        match = RULE.match(line)
        if heading:
            begin(heading.group(1), line, True)
        elif line.startswith("# ") or line.startswith("## "):
            current, heading_mode = None, False
        elif match and not heading_mode:
            begin(match.group(1), line, False)
        elif index_open and line.startswith("| ") and " | " in line:
            parts = [x.strip() for x in line.strip("|").split("|")]
            if len(parts) == 2 and parts[0] not in ("Task", "---"):
                if parts[0] in groups:
                    raise ValueError("Duplicate task group: " + parts[0])
                groups[parts[0]] = [x.strip() for x in parts[1].split(";") if x.strip()]
        elif current:
            # Heading rules include their complete prose and nested lists. Bold
            # bullet rules include continuation text until the next named rule.
            # Never silently drop newly appended unindented sections.
            rules[current].append(line)
    return {k: "\n".join(v).rstrip() for k, v in rules.items()}, groups

def check_index(rules, groups):
    listed = {rule for values in groups.values() for rule in values}
    return sorted(set(rules)-listed),sorted(listed-set(rules))

def select(rules,groups,task=None,names=()):
    chosen=[]
    if task:
        if task not in groups:
            raise ValueError("Unknown task: "+task)
        chosen.extend(groups[task])
    chosen.extend(names)
    if not chosen:
        raise ValueError("Select --task or --rule (see --list)")
    result=[]
    for name in dict.fromkeys(chosen):
        if name not in rules:
            raise ValueError("Unknown rule: "+name)
        result.append(rules[name])
    return "\n\n".join(result)

# Curated UI symptom vocabulary, not an instruction classifier or a semantic model.
# Phrase matches are bounded by whole tokens; both source and alias terms are
# reported separately to avoid presenting inferred words as literal query hits.
STOP = set("a an and are as at be but by can cannot do does for from had has have how i if in into is it its may my of on or our should so than that the their them then there these they this to too up use was we were what when where which while will with without would you your after before still actual real same recipe recipes example examples guide guidance".split())
ALIASES = {
    "snackbar": "toast notification", "notification": "toast",
    "timed out": "expiry collapse", "expired": "expiry collapse toast action recovery",
    "current nav item": "route section membership",
    "status pill": "badge", "profile options": "account dropdown",
    "hamburger": "mobile navigation sheet", "below the fold": "scrollport",
    "account footer": "mobile scrollport", "underlying account footer": "scrollport overflow",
    "neighboring control": "adjacent action", "assignee": "select choice",
    "reversal link": "undo recovery", "signoff": "dependent approval",
    "clearance": "authorization", "revoked": "reverse restore",
    "theme switching": "mounted notification theme transition",
    "switching palette": "mounted notification theme transition",
    "leave a dirty editor": "guard navigation", "keep working": "keep editing",
    "jump somewhere else": "guard re entry", "painted body": "paint toast",
    "pill spring": "svg motion animation",
    "outside click": "dismissable layer outside event",
    "lands on document": "focus body", "focus vanishes": "focus body",
    "user profile": "account", "beneath screen": "offscreen", "below viewport": "offscreen",
    "below scroll": "offscreen", "sections expanded": "expanded group",
    "state chip": "badge", "sits higher": "baseline alignment", "centers disagree": "baseline alignment",
    "nav item": "menu route", "sheet item": "menu route", "dismiss drawer": "close mobile menu",
    "hide drawer": "close mobile menu", "existing path": "same current route",
    "targets html": "body pointer lock", "following stage": "downstream dependency",
}
# Explicit rule-title vocabulary; never used as authoritative classification.
RULE_HINTS = {'Keep a compound action lane stable across selected-label lengths': 'select short long label intrinsic width wrap adjacent primary action old center moves wrong route grid slot',
 'A committed Select must release the next adjacent action': 'select choosing choice committed dropdown exit pointer '
                                                             'lock body next click missed mutation hold swallowed',
 'Make verified owner lifecycle a reusable preflight, not an optional recommendation': 'select closed content class '
                                                                                       'committed adjacent action '
                                                                                       'immediate pointer preflight',
 'Keep next-step navigation out of the live feedback lane': 'toast notification feedback next continue back route '
                                                            'short desktop obstruction intercepted accidental undo',
 'Recovery lifecycle is part of owner binding, not an optional polish pass': 'passive expiry collapsed hidden undo '
                                                                             'keyboard focus body offscreen restore '
                                                                             'exact operation',
 'Constrain the actual mobile navigation scrollport': 'mobile short sheet drawer expanded group account footer '
                                                      'unreachable scroll wheel touch inner flex overflow',
 'One main landmark and complete mobile route dismissal': 'main landmark sidebar inset duplicated mobile same current '
                                                          'menu route close account icon rail clipped text label',
 'Rapid dirty-guard re-entry must survive the previous exit': 'dirty unsaved keep editing immediate new confirmation '
                                                              'rapid close layer guard',
 'Reused guard DOM can receive a delayed outside event after reopening': 'reopened guard dismissal outside event '
                                                                         'iframe old content reused key new epoch',
 'Resolve actual route identity before rendering business actions': 'unknown malformed invalid extra path route '
                                                                    'segment detail id not found return',
 'Reverse dependent approvals and the complete accepted delta': 'upstream downstream prerequisite accepted approval '
                                                                'rollback undo token status owner fields exact delta',
 'Visual consistency and measurable alignment': 'badge button icon text baseline alignment misaligned typography '
                                                'spacing component',
 'Keep chosen shape in the actual Button variant recipe': 'composed trigger data slot button capsule radius height '
                                                          'overwritten peer',
 'Nested account menu is a distinct keyboard layer': 'nested account dropdown escape closes outer sheet keyboard menu',
 'Defer changed-route heading focus until both route commit and Sheet release': 'modal sheet guard close autofocus '
                                                                                'destination heading stale focus '
                                                                                'current route opener',
 'Mounted notification theme transition': 'mounted toast current theme dark light fill backing foreground contrast',
 'Form validation and lossless editing': 'optional blank missing field submission validation preserve raw text whitespace input loss',
 'Route-owned state isolation': 'state scope record id draft route reset quantity decimal overprecision numeric input',
 'Inspect painted toast internals, not only the shell': 'toast svg body pill painted canvas bounds overflow scaled hit '
                                                        'reduced spring',
 'Temporal control owner (HeroUI) and general controls (shadcn)': 'date time range picker calendar month arrow modal '
                                                                  'popup controlled owner',
 'Rendered media semantics': 'image alternate alt text accessible name reviewed metadata',
 'Motion evidence protocol': 'reduced motion normal transition frame geometry opacity stable animation'}

def tokens(s):
    words=re.findall(r"[a-z0-9]+",s.casefold())
    def stem(w):
        if len(w)>5 and w.endswith("ies"):return w[:-3]+"y"
        if len(w)>5 and w.endswith("ing"):return w[:-3]
        if len(w)>4 and w.endswith("ed"):return w[:-2]
        if len(w)>4 and w.endswith("s") and not w.endswith(("ss","us","is")):return w[:-1]
        return w
    return [stem(w) for w in words if w not in STOP and len(w)>1]

def rank(rules, query, expand=True):
    """Return up to three ranked lexical suggestions with transparent matches."""
    literal=set(tokens(query))
    normalized=" "+" ".join(re.findall(r"[a-z0-9]+",query.casefold()))+" "
    inferred=set()
    if expand:
        for phrase, extra in ALIASES.items():
            if " "+phrase+" " in normalized:
                inferred.update(tokens(extra))
    inferred-=literal
    if not literal:return []
    headings={k:Counter(tokens(k)) for k in rules}
    bodies={k:Counter(tokens(v.partition("\n")[2])) for k,v in rules.items()}
    # Bullet rules sometimes have meaningful prose on first line. Include it
    # without double-counting the title; heading rules use following lines.
    for k,v in rules.items():
        first=v.partition("\n")[0]
        if RULE.match(first):bodies[k].update(tokens(first.split(":**",1)[1]))
    hints={k:set(tokens(RULE_HINTS.get(k,""))) if expand else set() for k in rules}
    vocabulary=literal|inferred
    df={t:sum(t in headings[k] or t in bodies[k] for k in rules) for t in vocabulary}
    idf={t:math.log(1+len(rules)/(1+n)) for t,n in df.items()}
    results=[]
    for k in rules:
        matched={t for t in vocabulary if t in headings[k] or t in bodies[k]}
        hinted=vocabulary & hints[k]
        if not matched and not hinted:continue
        score=sum(idf[t]*(1 if t in literal else .72)*(4*(t in headings[k])+min(bodies[k][t],3)*.65+2.5*(t in hinted)) for t in matched|hinted)
        results.append((k,score,sorted(matched&literal),sorted(matched&inferred),sorted(hinted)))
    results.sort(key=lambda r:(-r[1],r[0].casefold()))
    return results[:3]

def print_query(rules, query):
    results=rank(rules,query)
    if not results:
        print("No lexical match. No authoritative result; use --list and select an exact --rule.")
        return
    print("Ranked suggestions only (not authoritative); inspect the exact rule with --rule.")
    if len(results)>1 and results[1][1]>=.8*results[0][1]:
        print("Ambiguous ranking: leading scores are close.")
    for name,score,matched,inferred,hints in results:
        print(f"{name} | score={score:.2f} | matched={', '.join(matched) or '-'} | aliases={', '.join(inferred) or '-'} | rule-hints={', '.join(hints) or '-'}")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--list",action="store_true")
    p.add_argument("--check-index",action="store_true")
    p.add_argument("--task")
    p.add_argument("--rule",action="append",default=[])
    p.add_argument("--query",help="Find up to three non-authoritative ranked rule-name suggestions")
    a=p.parse_args(argv)
    if a.query is not None and (a.list or a.check_index or a.task or a.rule):
        p.error("--query cannot be combined with exact selection or index options")
    try:
        ref=Path(__file__).resolve().parents[1]/"references/interaction-quality.md"
        rules,groups=parse(ref.read_text())
        missing,unknown=check_index(rules,groups)
        if a.query is not None:
            print_query(rules,a.query);return 0
        if a.check_index:
            if missing or unknown:
                print("Missing:",missing,"Unknown:",unknown);return 1
            print(f"Indexed {len(rules)} rules across {len(groups)} task groups.");return 0
        if a.list:
            for task,names in groups.items():print(f"{task}: {'; '.join(names)}")
            return 0
        print(select(rules,groups,a.task,a.rule));return 0
    except (OSError,ValueError) as e:
        print(f"Reference selection error: {e}");return 2

if __name__=="__main__":
    raise SystemExit(main())
