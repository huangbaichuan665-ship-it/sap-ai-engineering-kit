"""Compare two small requirement lists by stable ID. No inferred sign-off."""
import argparse
import json
from pathlib import Path


def distinct(pairs):
    if len(dict(pairs))!=len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def read(path):
    rows=json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=distinct)
    if not isinstance(rows,list) or not rows:
        raise ValueError("Provide a nonempty list")
    items={}
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"id","source","rule","tests","confirmed"}:
            raise ValueError("Invalid requirement")
        def label(v):
            return isinstance(v,str) and bool(v.strip()) and v==v.strip()
        if (not all(label(row[k]) for k in ("id","source","rule"))
                or row["id"] in items or type(row["confirmed"]) is not bool
                or not isinstance(row["tests"],list) or not all(map(label,row["tests"]))
                or len(set(row["tests"]))!=len(row["tests"])):
            raise ValueError("Missing or duplicate ID, source, rule, test or confirmation")
        items[row["id"]]=row
    return items


def review(old,new):
    findings=[]
    for key in dict.fromkeys([*old,*new]):
        a,b=old.get(key),new.get(key)
        flags=[]
        if not a:
            flags.append("added")
        elif not b:
            flags.append("removed")
        else:
            for field in ("source","rule"):
                if a[field]!=b[field]:
                    flags.append("changed_"+field)
            if a["confirmed"] and not b["confirmed"]:
                flags.append("lost_confirmation")
            if set(a["tests"])-set(b["tests"]):
                flags.append("lost_tests")
            if set(b["tests"])-set(a["tests"]):
                flags.append("new_tests")
        if b:
            if not b["confirmed"]:
                flags.append("unconfirmed")
            if not b["tests"]:
                flags.append("no_tests")
        if flags:
            prior=set(a["tests"]) if a else set()
            current=set(b["tests"]) if b else set()
            findings.append(dict(id=key,review=flags,missing_tests=sorted(prior-current),
                                 added_tests=sorted(current-prior),retest=sorted(prior|current)))
    return findings


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path)
    parser.add_argument("revision",type=Path)
    args=parser.parse_args()
    try:
        result=review(read(args.baseline),read(args.revision))
    except (ValueError,OSError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))
    raise SystemExit(int(bool(result)))
