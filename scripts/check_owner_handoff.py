#!/usr/bin/env python3
"""Check captured physical owner-handoff observations, not source declarations.

Input: JSON list of cases with label, kind (select_to_mutation or feedback_to_route),
viewport {width,height}, mode, theme, trigger_time_ms (actual originating event),
phase (immediate or expanded), events (actual next pointerdown, pointerup, click,
each with time_ms, intended_hit bool, target nonempty, body_pointer_events),
after {expected_outcome, actual_outcome},
pre_event {expected_owner, actual_owner, overlay_closed, active_feedback},
mutation case before_count, after_count, expected_token and actual_token;
route case expected_url, actual_url, expected_guard, actual_guard, before_count,
after_count, expected_token and actual_token (must remain unchanged).

Immediate evidence must not use locator auto-wait, a scripted delay, or a
scripted scroll; record actual gap <= predeclared 100ms. Expanded cases require
actual active feedback at the event. This checker cannot record browser events
or prove the supplied observation provenance. Preserve raw recorder output.
"""
import argparse,json,math,sys

def num(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):
        raise ValueError('finite number required')
    return x

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def evaluate(c):
    for key in ('label','theme'):
        if not nonempty(c[key]): raise ValueError(f'{key} required')
    if c['kind'] not in ('select_to_mutation','feedback_to_route'): raise ValueError('unknown kind')
    if c['mode'] not in ('normal','reduced'): raise ValueError('unknown mode')
    if c['phase'] not in ('immediate','expanded'): raise ValueError('unknown phase')
    for size in ('width','height'):
        if num(c['viewport'][size])<=0: raise ValueError('positive viewport required')
    events=c['events']; expected=['pointerdown','pointerup','click']
    if [e['type'] for e in events]!=expected: raise ValueError('actual next pointerdown/up/click required in order')
    times=[num(e['time_ms']) for e in events]; start=num(c['trigger_time_ms'])
    if start>times[0] or any(b<a for a,b in zip(times,times[1:])): raise ValueError('chronological event timings required')
    if any(not nonempty(e['target']) or not nonempty(e['body_pointer_events']) or not isinstance(e['intended_hit'],bool) for e in events): raise ValueError('actual event target/hit/body ownership required')
    gap=times[0]-start; failures=[]
    if c['phase']=='immediate':
        if c.get('auto_wait') is not False or c.get('scripted_delay') is not False or c.get('scripted_scroll') is not False or gap>100:
            raise ValueError('immediate evidence requires <=100ms and explicit no wait/delay/scroll')
    elif c['pre_event']['active_feedback'] is not True:
        raise ValueError('expanded case requires actually active feedback')
    if c['pre_event']['actual_owner']!=c['pre_event']['expected_owner']: failures.append('wrong confirmed owner')
    if not events[0]['intended_hit'] or not events[-1]['intended_hit']: failures.append('physical target missed')
    if events[0]['body_pointer_events']=='none': failures.append('body still pointer locked')
    after=c['after'];
    if not nonempty(after['expected_outcome']) or after['actual_outcome']!=after['expected_outcome']: failures.append('requested outcome missing')
    if c['kind']=='select_to_mutation':
        if c['phase']!='immediate': raise ValueError('Select gate requires immediate replay')
        if c['pre_event']['overlay_closed'] is not True: failures.append('Select did not close')
        if num(c['after_count'])!=num(c['before_count'])+1: failures.append('mutation count not exactly +1')
        if not nonempty(c['expected_token']) or c['actual_token']!=c['expected_token']: failures.append('exact mutation token missing')
    else:
        if c['actual_url']!=c['expected_url']: failures.append('incorrect route')
        if c['actual_guard']!=c['expected_guard']: failures.append('incorrect guard')
        if num(c['after_count'])!=num(c['before_count']): failures.append('unintended mutation during navigation')
        if not nonempty(c['expected_token']) or c['actual_token']!=c['expected_token']: failures.append('unexpected recovery/mutation token change')
    return {'label':c['label'],'pass':not failures,'gap_ms':gap,'reason':'; '.join(failures) if failures else 'actual physical target and authority outcome agree'}

def workspace_matrix(cases, results, themes=("light", "dark")):
    """Count distinct qualifying physical cases; attempts and coverage differ.

    Caller must still verify other applicable pre-replication gates and retain
    raw evidence. A successful subset or repeated replay is not a full matrix.
    """
    if not themes or len(set(themes))!=len(themes) or any(x not in ("light","dark") for x in themes):
        raise ValueError("themes must be distinct light/dark implemented themes")
    kinds=(("select_to_mutation","immediate"),("feedback_to_route","immediate"),("feedback_to_route","expanded"))
    required={(w,520,t,m,k,p) for w in (320,360,1280) for t in themes for m in ("normal","reduced") for k,p in kinds}
    qualified=set();duplicates=[];extras=[];seen=set()
    for c,r in zip(cases,results):
        if not isinstance(c,dict):continue
        label=c.get("label")
        if isinstance(label,str) and label in seen:
            duplicates.append(label);continue
        if isinstance(label,str):seen.add(label)
        try:k=(c["viewport"]["width"],c["viewport"]["height"],c["theme"],c["mode"],c["kind"],c["phase"])
        except (KeyError,TypeError):continue
        if k not in required:
            extras.append(label);continue
        if r.get("pass"):qualified.add(k)
    return {"required":len(required),"qualified":len(qualified),"missing":[list(k) for k in sorted(required-qualified)],"duplicate_attempt_labels":duplicates,"outside_scope_attempt_labels":extras,"pass":qualified==required and not duplicates}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('observations');ap.add_argument('--workspace-matrix',action='store_true',help='Require distinct 320/360/1280x520 normal/reduced Select, immediate and expanded feedback cases');ap.add_argument('--themes',default='light,dark',help='Comma-separated implemented themes for workspace matrix');a=ap.parse_args()
    try:
        with open(a.observations,encoding='utf-8') as f: cases=json.load(f)
        if not isinstance(cases,list) or not cases: raise ValueError('nonempty cases required')
        out=[]
        for c in cases:
            try: out.append(evaluate(c))
            except (KeyError,TypeError,ValueError) as e: out.append({'label':c.get('label','unknown') if isinstance(c,dict) else 'unknown','pass':False,'reason':str(e),'inconclusive':True})
        if a.workspace_matrix:
            matrix=workspace_matrix(cases,out,tuple(x.strip() for x in a.themes.split(',') if x.strip()));print(json.dumps({'attempts':out,'workspace_matrix':matrix},indent=2));return 0 if matrix['pass'] else 1
        print(json.dumps(out,indent=2));return 0 if all(x['pass'] for x in out) else 1
    except (OSError,ValueError) as e: print(str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
