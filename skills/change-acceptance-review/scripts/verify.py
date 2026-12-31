"""Check a narrow change against independent expectations and a failing witness."""
import argparse
import json
from pathlib import Path
from lesson import parse, calculate


def reject_duplicates(pairs):
    if len(dict(pairs))!=len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def cases(path):
    spec=json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=reject_duplicates)
    if (not isinstance(spec,dict) or set(spec)!={"id","source","rule","cases"}
            or spec["rule"]!="count_distinct_cards" or not isinstance(spec["cases"],list)
            or not all(isinstance(spec[k],str) and spec[k] and spec[k]==spec[k].strip()
                       for k in ("id","source"))):
        raise ValueError("Check requirement, source, rule and cases")
    seen=set()
    coverage=set()
    for c in spec["cases"]:
        if (not isinstance(c,dict) or set(c)!={"id","rows","expected"}
                or not isinstance(c["id"],str) or not c["id"] or c["id"]!=c["id"].strip() or c["id"] in seen
                or type(c["expected"]) is not int or c["expected"]<0
                or not isinstance(c["rows"],list)
                or not all(isinstance(x,str) and x.isascii() and x.isalpha()
                           and x.isupper() for x in c["rows"])):
            raise ValueError("Check test ID, synthetic rows and expected count")
        seen.add(c["id"])
        rows=c["rows"]
        if not rows:
            coverage.add("empty")
        elif len(set(rows))!=len(rows):
            coverage.add("repeat")
        elif len(rows)>=2:
            coverage.add("separate")
    if coverage!={"empty","separate","repeat"}:
        raise ValueError("Keep the empty, separate and repeated-card scenarios")
    return spec


def verify(before,after,spec):
    a,b=parse(before),parse(after)
    left,right=a["span"]
    same_context=(a["text"][:left]+"DISTINCT card_id"+a["text"][right:]==b["text"]
                  and a["bom"]==b["bom"] and a["mode"]=="rows" and b["mode"]=="cards")
    evidence=[]
    for c in spec["cases"]:
        old=calculate(a["mode"],c["rows"])
        new=calculate(b["mode"],c["rows"])
        expected=c["expected"]
        evidence.append(dict(id=c["id"],expected=expected,before=old,after=new,
                             fixed=old!=expected and new==expected,matched=new==expected))
    ok=same_context and all(c["matched"] for c in evidence) and any(c["fixed"] for c in evidence)
    return dict(requirement=spec["id"],source=spec["source"],only_planned_change=same_context,
                evidence=evidence,verdict="offline_match" if ok else "review_required")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    parser.add_argument("cases",type=Path)
    args=parser.parse_args()
    try:
        result=verify(args.before,args.after,cases(args.cases))
    except (ValueError,OSError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))
    raise SystemExit(int(result["verdict"]!="offline_match"))
