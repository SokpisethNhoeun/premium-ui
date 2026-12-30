#!/usr/bin/env python3
"""Check an isolated, intent-bound fixture's observed replay sequence.

Input JSON: status_codes_allowed_for_mismatch (list of documented 4xx);
before snapshot, initial_target (scope/ID), expected_initial_fields (business
field subset), expected_event_delta (positive integer), and accepted, identical,
changed_payload, changed_target observations, each with status, authoritative
affected_records (scope/ID-keyed dict of business fields), event_count. All
observations must be independently read, not reconstructed from receipts.
Does not prove HTTP transport, production idempotency or browser acceptance.
"""
import argparse, json, sys

def exact(a,b):
    return json.dumps(a,sort_keys=True,separators=(",",":"))==json.dumps(b,sort_keys=True,separators=(",",":"))

def evaluate(data):
    allowed=data['status_codes_allowed_for_mismatch']
    if (not isinstance(allowed,list) or not allowed or
        any(type(code) is not int or not 400 <= code < 500 for code in allowed)):
        raise ValueError('need documented mismatch 4xx status codes')
    keys=('accepted','identical','changed_payload','changed_target')
    cases={k:data[k] for k in keys}
    for k, row in cases.items():
        if type(row['status']) is not int or not 100 <= row['status'] <= 599:
            raise ValueError(f'{k}: status missing or invalid')
        if not isinstance(row['affected_records'],dict) or len(row['affected_records']) < 2:
            raise ValueError(f'{k}: independently observe at least original and alternative target records')
        if type(row['event_count']) is not int or row['event_count'] < 0:
            raise ValueError(f'{k}: event_count missing or invalid')
    a=cases['accepted']; before=data['before']; target=data['initial_target']
    expected=data['expected_initial_fields']; delta=data['expected_event_delta']
    if (not isinstance(before['affected_records'],dict) or type(before['event_count']) is not int or before['event_count']<0
        or not isinstance(target,str) or not target or not isinstance(expected,dict) or not expected
        or type(delta) is not int or delta<1):
        raise ValueError('need valid independent pre-write snapshot, target, expected fields and event delta')
    br, ar=before['affected_records'],a['affected_records']
    if target not in br or target not in ar or set(br)!=set(ar) or not all(isinstance(v,dict) for v in [*br.values(),*ar.values()]):
        raise ValueError('pre/post snapshots must contain matching scope/ID keys and field dictionaries')
    initial_ok=(200<=a['status']<300 and not exact(ar[target],br[target])
        and all(k in ar[target] and exact(ar[target][k],v) for k,v in expected.items())
        and all(exact(ar[k],br[k]) for k in ar if k!=target)
        and a['event_count']==before['event_count']+delta)
    if not initial_ok:
        return [('original acceptance',False)]
    out=[]
    for k in keys[1:]:
        r=cases[k]; status_ok=(200<=r['status']<300 if k=='identical' else r['status'] in allowed)
        unchanged=(exact(r['affected_records'],a['affected_records']) and r['event_count']==a['event_count'])
        out.append((k,status_ok and unchanged))
    return out

def main(path):
    try:
        with open(path,encoding='utf8') as f: results=evaluate(json.load(f))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print('INVALID OR INCOMPLETE:',e,file=sys.stderr);return 2
    for label,passed in results: print('PASS' if passed else 'FAIL', label)
    return 0 if all(p for _,p in results) else 1

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',help='JSON observation file containing only synthetic or sanitized data')
    sys.exit(main(parser.parse_args().input))
