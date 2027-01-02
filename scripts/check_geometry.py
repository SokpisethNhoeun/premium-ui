#!/usr/bin/env python3
"""Check explicitly selected CSS-pixel measurements from a rendered UI.

This is not a browser, DOM scanner, pointer hit test, or accessibility audit.
See --help for case schema. Measurements must share a coordinate space.
"""
import argparse
import json
import math
import sys


def number(value, label, minimum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite number")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        raise ValueError(f"{label} must be a finite number")
    value = float(value)
    if minimum is not None and value < minimum:
        raise ValueError(f"{label} must be >= {minimum}")
    return value


def rect(value, label):
    if not isinstance(value, dict) or set(value) != {"left", "top", "right", "bottom"}:
        raise ValueError(f"{label} must have left, top, right, bottom edges")
    l, t, r, b = (number(value[k], f"{label}.{k}") for k in ("left", "top", "right", "bottom"))
    if r <= l or b <= t:
        raise ValueError(f"{label} must have positive width and height; do not measure hidden elements")
    return l, t, r, b


def checks(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError("input must be a nonempty array of cases")
    seen = set()
    results = []
    for i, case in enumerate(cases):
        if not isinstance(case, dict):
            raise ValueError(f"case {i} must be an object")
        name = case.get("name")
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError(f"case {i} must have a distinct nonempty name")
        seen.add(name)
        kind = case.get("kind")
        fields = {"name", "kind"}
        allowed = {
            "width": ({"client", "scroll"}, {"tolerance"}),
            "feedback-clearance": ({"viewport", "target", "receipt", "expected_target", "feedback_active", "operation_scroll", "scripted_scroll", "hits"}, set()),
            "overlay-stability": ({"viewport", "overlay", "background_before", "background_open", "background_after", "anchor_max_top", "scroll_before", "scroll_after"}, {"tolerance"}),
            "overlay-scroll": ({"scroll_before", "scroll_open", "scroll_after", "layout_before", "layout_open", "layout_after"}, {"tolerance"}),
            "scrollbar-stability": ({"axis", "before", "overflowing", "after", "offset_before", "offset_after", "affordance_visible"}, {"tolerance"}),
            "containment": ({"outer", "inner"}, {"tolerance"}),
            "interactive-clip": ({"viewport","clip","target","expected_target","hits","sample_mode"}, {"tolerance"}),
            "compound-control": ({"control","clip","value","indicator","expected_label","actual_label","client","scroll","direction","minimum_gap"}, {"tolerance"}),
            "multiline-compound-action": ({"control","value_ranges","indicator","action_before","action_after","expected_label","actual_label","direction","minimum_gap"}, {"tolerance"}),
            "alignment": ({"positions", "tolerance"}, set()),
            "target": ({"rect", "minimum"}, set()),
            "capsule-peers": ({"peers", "minimum"}, {"tolerance"}),
            "overlap": ({"a", "b"}, {"tolerance"}),
            "gap": ({"end", "next_start", "minimum"}, set()),
            "scroll-boundary": ({"page_client", "page_scroll", "container_client", "container_scroll", "page_offset_before", "page_offset_after", "inner_offset_before", "inner_offset_after", "expected_target", "focused_target", "expected_result", "observed_result"}, set()),
        }
        if not isinstance(kind, str) or kind not in allowed:
            raise ValueError(f"{name}: unrecognized kind")
        required, optional = allowed[kind]
        if not required <= case.keys() or set(case) - fields - required - optional:
            raise ValueError(f"{name}: unexpected or missing fields for {kind}")
        tol = number(case.get("tolerance", 0), f"{name}.tolerance", 0)
        if kind == "width":
            client = number(case["client"], f"{name}.client", 0)
            scroll = number(case["scroll"], f"{name}.scroll", 0)
            if client == 0 or scroll == 0:
                raise ValueError(f"{name}: widths must be positive")
            excess = max(0.0, scroll-client)
            passed, detail = excess <= tol, f"overflow {excess:g}px (allowed {tol:g}px)"
        elif kind == "feedback-clearance":
            # Sample actual rendered hit targets with one expanded receipt, at the
            # operation-produced scroll position. This is a checker, not a browser recorder.
            vl, vt, vr, vb = rect(case["viewport"], f"{name}.viewport")
            l, t, r, b = rect(case["target"], f"{name}.target")
            rect(case["receipt"], f"{name}.receipt")
            scroll = number(case["operation_scroll"], f"{name}.operation_scroll", 0)
            for key in ("feedback_active", "scripted_scroll"):
                if not isinstance(case[key], bool):
                    raise ValueError(f"{name}.{key} must be a boolean")
            expected = case["expected_target"]
            if not isinstance(expected, str) or not expected.strip():
                raise ValueError(f"{name}: expected target identity required")
            hits = case["hits"]
            if not isinstance(hits, list) or len(hits) != 5:
                raise ValueError(f"{name}: five actual center/axis-flank hit observations required")
            centers = {"center": (.5, .5), "left": (.15, .5), "right": (.85, .5),
                       "top": (.5, .15), "bottom": (.5, .85)}
            seen_points, misses = set(), []
            for hit in hits:
                if not isinstance(hit, dict) or set(hit) != {"point", "x", "y", "target"}:
                    raise ValueError(f"{name}: invalid hit observation")
                point = hit["point"]
                if not isinstance(point, str) or point not in centers or point in seen_points:
                    raise ValueError(f"{name}: distinct named hit points required")
                seen_points.add(point)
                x, y = number(hit["x"], f"{name}.{point}.x"), number(hit["y"], f"{name}.{point}.y")
                fx, fy = centers[point]
                if max(abs(x-(l+(r-l)*fx)), abs(y-(t+(b-t)*fy))) > .75:
                    raise ValueError(f"{name}.{point}: sampled coordinates do not match current target")
                actual = hit["target"]
                if not isinstance(actual, str) or not actual.strip():
                    raise ValueError(f"{name}.{point}: actual target identity required (use 'none' if absent)")
                if actual != expected:
                    misses.append(point + "→" + actual)
            contained = vl <= l and vt <= t and r <= vr and b <= vb
            passed = contained and case["feedback_active"] and not case["scripted_scroll"] and not misses
            detail = (f"actual expanded feedback={case['feedback_active']}; operation scroll={scroll:g}px; "
                      f"target contained={contained}; five sampled hits; misses: {', '.join(misses) or 'none'}")
        elif kind == "overlay-stability":
            vl,vt,vr,vb = rect(case["viewport"], f"{name}.viewport")
            ol,ot,orr,ob = rect(case["overlay"], f"{name}.overlay")
            before = rect(case["background_before"], f"{name}.background_before")
            opened = rect(case["background_open"], f"{name}.background_open")
            after = rect(case["background_after"], f"{name}.background_after")
            max_top = number(case["anchor_max_top"], f"{name}.anchor_max_top")
            sb = number(case["scroll_before"], f"{name}.scroll_before", 0)
            sa = number(case["scroll_after"], f"{name}.scroll_after", 0)
            if not vt <= max_top <= vb:
                raise ValueError(f"{name}: anchor_max_top must be a declared viewport coordinate")
            escape = max(0.0, vl-ol, vt-ot, orr-vr, ob-vb, ot-max_top)
            shift = max(abs(x-y) for r in (opened,after) for x,y in zip(before,r))
            drift = abs(sa-sb)
            passed = max(escape,shift,drift) <= tol
            detail = f"overlay/anchor escape {escape:g}px; background shift {shift:g}px; final scroll drift {drift:g}px (allowed {tol:g}px)"
        elif kind == "scrollbar-stability":
            # Compare the same actual viewport and stable landmark at identical
            # scroll origin. Cross available excludes borders, never scrollbar.
            axis = case["axis"]
            if tol > 1:
                raise ValueError(f"{name}: scrollbar tolerance cannot exceed 1 CSS px")
            if axis not in ("x", "y"):
                raise ValueError(f"{name}: physical scroll axis x or y required")
            if not isinstance(case["affordance_visible"], bool):
                raise ValueError(f"{name}: observed affordance visibility must be boolean")
            observations = []
            for stage in ("before", "overflowing", "after"):
                raw = case[stage]
                if not isinstance(raw, dict) or set(raw) != {"client_axis", "scroll_axis", "client_cross", "available_cross", "landmark"}:
                    raise ValueError(f"{name}.{stage}: actual viewport measurements and landmark required")
                client, extent, cross, available = (number(raw[k], f"{name}.{stage}.{k}", 1)
                    for k in ("client_axis", "scroll_axis", "client_cross", "available_cross"))
                landmark = rect(raw["landmark"], f"{name}.{stage}.landmark")
                if extent + tol < client or cross > available + tol:
                    raise ValueError(f"{name}.{stage}: impossible scroll or content extent")
                observations.append((client, extent, cross, available, landmark))
            before, overflowing, after = observations
            gutter = max(max(0, o[3]-o[2]) for o in observations)
            cross_drift = max(abs(o[i]-before[i]) for o in (overflowing,after) for i in (2,3))
            axis_drift = max(abs(o[0]-before[0]) for o in (overflowing,after))
            landmark_drift = max(abs(a-b) for o in (overflowing,after) for a,b in zip(o[4],before[4]))
            toggled = before[1]-before[0] <= tol and overflowing[1]-overflowing[0] > tol and after[1]-after[0] <= tol
            start, end = (number(case[k], f"{name}.{k}", 0) for k in ("offset_before", "offset_after"))
            real_scroll = end-start > tol and end <= overflowing[1]-overflowing[0]+tol
            passed = (toggled and real_scroll and case["affordance_visible"]
                      and max(gutter,cross_drift,axis_drift,landmark_drift) <= tol)
            detail = (f"overflow toggled={toggled}; max scrollbar gutter {gutter:g}px; cross drift {cross_drift:g}px; "
                      f"axis drift {axis_drift:g}px; landmark drift {landmark_drift:g}px; "
                      f"observed scroll movement {end-start:g}px; affordance visible={case['affordance_visible']} (allowed {tol:g}px)")
        elif kind == "overlay-scroll":
            # Genuine input from visible opener while scrolled. Measure same rendered layout box,
            # not documentElement.clientWidth (which can change despite stable reserved gutter).
            sb, so, sa = (number(case[k], f"{name}.{k}", 0) for k in
                          ("scroll_before", "scroll_open", "scroll_after"))
            cb, co, ca = (number(case[k], f"{name}.{k}", 1) for k in
                          ("layout_before", "layout_open", "layout_after"))
            if sb <= 0:
                raise ValueError(f"{name}: scrolled overlay requires a nonzero initial background offset")
            scroll_drift = max(abs(so-sb), abs(sa-sb))
            width_drift = max(abs(co-cb), abs(ca-cb))
            passed = max(scroll_drift, width_drift) <= tol
            detail = (f"background scroll {sb:g}→{so:g}→{sa:g}px; "
                      f"rendered layout width {cb:g}→{co:g}→{ca:g}px; "
                      f"max drift {max(scroll_drift,width_drift):g}px (allowed {tol:g}px)")
        elif kind == "scroll-boundary":
            # Selected, deliberately wide LTR region, initially at its left edge.
            sizes = tuple(number(case[k], f"{name}.{k}", 1) for k in
                          ("page_client", "page_scroll", "container_client", "container_scroll"))
            pc, ps, cc, cs = sizes
            pb, pa, ib, ia = (number(case[k], f"{name}.{k}", 0) for k in
                               ("page_offset_before", "page_offset_after",
                                "inner_offset_before", "inner_offset_after"))
            if any(not isinstance(case[k], str) or not case[k].strip() for k in
                   ("expected_target", "focused_target", "expected_result", "observed_result")):
                raise ValueError(f"{name}: supply actual nonempty focus and action-result evidence")
            passed = (pc == ps and cc <= pc and cs > cc and pb == pa == ib == 0
                      and 0 < ia <= cs-cc and case["expected_target"] == case["focused_target"]
                      and case["expected_result"] == case["observed_result"])
            detail = (f"page {pc:g}/{ps:g}px, region {cc:g}/{cs:g}px, page offset {pb:g}→{pa:g}, "
                      f"inner offset {ib:g}→{ia:g}; actual named focus and action result must match")
        elif kind == "containment":
            l,t,r,b = rect(case["outer"], f"{name}.outer")
            il,it,ir,ib = rect(case["inner"], f"{name}.inner")
            excess = max(0.0, l-il, t-it, ir-r, ib-b)
            passed, detail = excess <= tol, f"max edge escape {excess:g}px (allowed {tol:g}px)"
        elif kind == "interactive-clip":
            vl,vt,vr,vb = rect(case["viewport"], f"{name}.viewport")
            cl,ct,cr,cb = rect(case["clip"], f"{name}.clip")
            l,t,r,b = rect(case["target"], f"{name}.target")
            if not(vl-tol<=cl<cr<=vr+tol and vt-tol<=ct<cb<=vb+tol):
                raise ValueError(f"{name}: effective target clip must be in viewport")
            expected=case["expected_target"]
            if not isinstance(expected,str) or not expected.strip():raise ValueError(f"{name}: named owner required")
            mode=case["sample_mode"]
            if mode=="axis15":dx,dy=(r-l)*.15,(b-t)*.15
            elif mode=="inset5":dx,dy=min(5,(r-l)/5),min(5,(b-t)/5)
            else:raise ValueError(f"{name}: sample mode must be axis15 or inset5")
            mx,my=(l+r)/2,(t+b)/2
            points={"center":(mx,my),"left":(l+dx,my),"right":(r-dx,my),"top":(mx,t+dy),"bottom":(mx,b-dy)}
            hits=case["hits"];seen_pts=set();misses=[]
            if not isinstance(hits,list) or len(hits)!=5:raise ValueError(f"{name}: five distinct actual axial observations required")
            for hit in hits:
                if not isinstance(hit,dict) or set(hit)!={"point","x","y","target"}:raise ValueError(f"{name}: malformed hit")
                k=hit["point"]
                if k not in points or k in seen_pts:raise ValueError(f"{name}: duplicate or nonaxial point")
                seen_pts.add(k);x,y=points[k]
                if max(abs(number(hit["x"],f"{name}.x")-x),abs(number(hit["y"],f"{name}.y")-y))>.75:
                    raise ValueError(f"{name}: actual sample does not match observed rectangle")
                if not isinstance(hit["target"],str) or not hit["target"]:raise ValueError(f"{name}: actual hit owner required")
                if hit["target"]!=expected:misses.append(k+"→"+hit["target"])
            excess=max(0,vl-l,vt-t,r-vr,b-vb,cl-l,ct-t,r-cr,b-cb)
            passed=excess<=tol and not misses
            detail=f"whole target escape {excess:g}px (allowed {tol:g}px), axial hit misses: {', '.join(misses) or 'none'}"
        elif kind == "compound-control":
            # An actual selected-value text Range and trailing indicator are
            # separately measured; correct whole-trigger hits alone miss ink overflow.
            ctl=rect(case["control"], f"{name}.control")
            clip=rect(case["clip"], f"{name}.clip")
            val=rect(case["value"], f"{name}.value")
            icon=rect(case["indicator"], f"{name}.indicator")
            for key in ("expected_label","actual_label"):
                if not isinstance(case[key],str) or not case[key].strip():
                    raise ValueError(f"{name}: nonempty selected label identities required")
            if case["direction"] not in ("ltr","rtl"):
                raise ValueError(f"{name}: actual inline direction required")
            client=number(case["client"],f"{name}.client",1)
            scroll=number(case["scroll"],f"{name}.scroll",1)
            gap_min=number(case["minimum_gap"],f"{name}.minimum_gap",0)
            def escape(inner,outer):
                return max(0,outer[0]-inner[0],outer[1]-inner[1],inner[2]-outer[2],inner[3]-outer[3])
            excess=max(escape(ctl,clip),escape(val,ctl),escape(icon,ctl),scroll-client,0)
            gap=icon[0]-val[2] if case["direction"]=="ltr" else val[0]-icon[2]
            label_matches=case["expected_label"]==case["actual_label"]
            passed=excess<=tol and gap>=gap_min-tol and label_matches
            detail=(f"compound containment/scroll escape {excess:g}px (allowed {tol:g}px); "
                    f"actual trailing gap {gap:g}px (required {gap_min:g}px); label match={label_matches}")
        elif kind == "multiline-compound-action":
            # Real loaded text Ranges; one rectangle per rendered line/fragment.
            # Separate from the pointer/clip/scroll acceptance checks.
            control = rect(case["control"], f"{name}.control")
            icon = rect(case["indicator"], f"{name}.indicator")
            before = rect(case["action_before"], f"{name}.action_before")
            after = rect(case["action_after"], f"{name}.action_after")
            raw = case["value_ranges"]
            if not isinstance(raw, list) or not raw:
                raise ValueError(f"{name}: nonempty actual selected text Ranges required")
            values = [rect(r, f"{name}.value_ranges[{i}]") for i,r in enumerate(raw)]
            if any(not isinstance(case[k],str) or not case[k].strip() for k in ("expected_label","actual_label")):
                raise ValueError(f"{name}: nonempty selected label identities required")
            direction=case["direction"]
            if direction not in ("ltr","rtl"):
                raise ValueError(f"{name}: actual inline direction required")
            min_gap=number(case["minimum_gap"],f"{name}.minimum_gap",0)
            escape=max(max(0,control[0]-r[0],control[1]-r[1],r[2]-control[2],r[3]-control[3]) for r in values+[icon])
            gap=min(icon[0]-r[2] if direction=="ltr" else r[0]-icon[2] for r in values)
            drift=max(abs(a-b) for a,b in zip(before,after))
            label_matches=case["expected_label"]==case["actual_label"]
            passed=escape<=tol and gap>=min_gap-tol and drift<=tol and label_matches
            detail=(f"{len(values)} actual range fragments; containment escape {escape:g}px; "
                    f"trailing gap {gap:g}px (required {min_gap:g}px); neighbor drift {drift:g}px "
                    f"(allowed {tol:g}px); label match={label_matches}")
        elif kind == "alignment":
            positions = case["positions"]
            if not isinstance(positions, list) or len(positions) < 2:
                raise ValueError(f"{name}: need at least two comparable landmarks")
            positions = [number(v, f"{name}.position") for v in positions]
            spread = max(positions)-min(positions)
            passed, detail = spread <= tol, f"landmark spread {spread:g}px (allowed {tol:g}px)"
        elif kind == "target":
            l,t,r,b = rect(case["rect"], f"{name}.rect")
            minimum = number(case["minimum"], f"{name}.minimum", 0)
            if minimum == 0:
                raise ValueError(f"{name}: minimum must be positive")
            w,h = r-l,b-t
            passed = min(w,h) >= minimum
            detail = f"{w:g}×{h:g}px box (chosen minimum {minimum:g}px each axis)"
        elif kind == "capsule-peers":
            # Use only explicitly selected same-role circular CSS-pixel capsules;
            # do not force capsule styling on cards, inputs or icon exceptions.
            peers = case["peers"]
            minimum = number(case["minimum"], f"{name}.minimum", 1)
            if not isinstance(peers, list) or len(peers) < 2:
                raise ValueError(f"{name}: need at least two actual peer buttons")
            names, compositions, heights, failures = set(), set(), [], []
            for j, peer in enumerate(peers):
                if not isinstance(peer, dict) or set(peer) != {"name", "composed", "rect", "radii"}:
                    raise ValueError(f"{name}: invalid peer {j}")
                pn = peer["name"]
                if not isinstance(pn, str) or not pn.strip() or pn in names or not isinstance(peer["composed"], bool):
                    raise ValueError(f"{name}: unique peer name and composed boolean required")
                names.add(pn)
                compositions.add(peer["composed"])
                l,t,r,b = rect(peer["rect"], f"{name}.{pn}.rect")
                w,h = r-l,b-t
                heights.append(h)
                raw = peer["radii"]
                if not isinstance(raw, list) or len(raw) != 4:
                    raise ValueError(f"{name}: four circular pixel corner radii required")
                radii = [number(v,f"{name}.{pn}.radius",0) for v in raw]
                if min(w,h) < minimum or min(radii) + tol < min(w,h)/2 or max(radii)-min(radii) > tol:
                    failures.append(pn)
            if compositions != {False, True}:
                raise ValueError(f"{name}: actual direct and composed peers required")
            spread = max(heights)-min(heights)
            passed = not failures and spread <= tol
            detail = f"{len(peers)} actual direct/composed peers; height spread {spread:g}px; failed shape/hit-box: {', '.join(failures) or 'none'}"
        elif kind == "gap":
            end = number(case["end"], f"{name}.end")
            start = number(case["next_start"], f"{name}.next_start")
            minimum = number(case["minimum"], f"{name}.minimum", 0)
            gap = start-end
            passed, detail = gap >= minimum, f"edge separation {gap:g}px (chosen minimum {minimum:g}px)"
        else:
            l,t,r,b = rect(case["a"], f"{name}.a")
            al,at,ar,ab = rect(case["b"], f"{name}.b")
            w,h = max(0.0,min(r,ar)-max(l,al)),max(0.0,min(b,ab)-max(t,at))
            passed, detail = w <= tol or h <= tol, f"intersection {w:g}×{h:g}px (edge tolerance {tol:g}px)"
        results.append((name, passed, detail))
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Input is a JSON array. Each case has name and kind: width(client,scroll[,tolerance]), interactive-clip(viewport,clip,target,expected_target,hits,sample_mode[,tolerance]), "
        "containment(outer,inner[,tolerance]), compound-control(control,clip,value,indicator,expected_label,actual_label,client,scroll,direction,minimum_gap[,tolerance]), multiline-compound-action(control,value_ranges,indicator,action_before,action_after,expected_label,actual_label,direction,minimum_gap[,tolerance]), alignment(positions,tolerance), target(rect,minimum), "
        "overlap(a,b[,tolerance]), gap(end,next_start,minimum), capsule-peers(peers,minimum[,tolerance]) with actual direct/composed names, rects and four equal circular computed px radii. Rect objects have left,top,right,bottom. All numbers are CSS pixels. "
        "overlay-stability requires viewport, overlay, background_before/open/after rects, anchor_max_top, scroll_before/after[,tolerance]. For scrolled menus additionally use overlay-scroll(scroll_before/open/after,layout_before/open/after[,tolerance]), with positive initial scroll and actual settled open/close measurements of the same rendered background layout box, not clientWidth. scroll-boundary requires actual LTR page/region client and scroll widths, before/after offsets, expected/focused target and expected/observed result (see interaction-quality.md). Exit 0=all supplied checks passed; 1=one or more failed; 2=invalid input. "
        "scrollbar-stability(axis x/y, before/overflowing/after with client_axis,scroll_axis,client_cross,available_cross,landmark; offset_before/after,affordance_visible[,tolerance]) proves zero gutter and stable geometry across an actual content-overflow transition, not accessibility alone. "
        "feedback-clearance requires viewport, target, receipt rects, expected_target, feedback_active, operation_scroll, scripted_scroll and five actual hit objects (point,x,y,target) at center/axis flanks. See acceptance workflow; this does not execute or replace real pointer tests. Use target and overlap for simple rectangular geometry only; exceptions and actual pointer tests require review."))
    parser.add_argument("input", help="JSON measurement file")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8") as fh:
            results = checks(json.load(fh))
    except (OSError, ValueError, TypeError) as exc:
        print(f"Invalid measurements: {exc}", file=sys.stderr)
        return 2
    for name, passed, detail in results:
        print(f"{'PASS' if passed else 'FAIL'} {name}: {detail}")
    count = sum(passed for _,passed,_ in results)
    print(f"{count}/{len(results)} selected geometry checks passed. Not a comprehensive accessibility audit.")
    return 0 if count == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
