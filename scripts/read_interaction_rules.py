#!/usr/bin/env python3
"""Print selected complete interaction rules without loading the whole reference.

Defaults to this skill's references/interaction-quality.md. List exact task groups,
select a task or one/more rule names, or validate references after adding a rule.
This is a navigation helper, not overall acceptance or instruction execution.
"""
import argparse
import re
from pathlib import Path

RULE = re.compile(r"^[-*] \*\*(.+?):\*\*")

def parse(text):
    rules = {}
    current = None
    groups = {}
    for line in text.splitlines():
        match = RULE.match(line)
        if match:
            current = match.group(1)
            if current in rules:
                raise ValueError("Duplicate rule: "+current)
            rules[current] = [line]
        elif current and (line.startswith("  ") or line.startswith("\t")):
            rules[current].append(line)
        elif line.startswith("| ") and " | " in line:
            parts = [x.strip() for x in line.strip("|").split("|")]
            if len(parts)==2 and parts[0] not in ("Task","---"):
                groups[parts[0]] = [x.strip() for x in parts[1].split(";") if x.strip()]
        elif line.startswith("#"):
            current = None
    return {k:"\n".join(v) for k,v in rules.items()},groups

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

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--list",action="store_true")
    p.add_argument("--check-index",action="store_true")
    p.add_argument("--task")
    p.add_argument("--rule",action="append",default=[])
    a=p.parse_args(argv)
    try:
        ref=Path(__file__).resolve().parents[1]/"references/interaction-quality.md"
        rules,groups=parse(ref.read_text())
        missing,unknown=check_index(rules,groups)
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
