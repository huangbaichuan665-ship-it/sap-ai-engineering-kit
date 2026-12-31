"""Design and review offline test cases. Never run a system or record a pass."""
import argparse
from lesson import differences, emit, read, require, specification, code


def design(spec):
    quantity = spec["quantity"]
    low, high = quantity["minimum"], quantity["maximum"]
    # Preserve every boundary role when two values coincide.
    integers = [(low-1,"below"), (low,"lower")]
    if high-low > 1:
        integers.append(((low+high)//2,"middle"))
    integers += [(high,"upper"), (high+1,"above")]
    rows = []
    for value, role in integers:
        if rows and rows[-1]["input"] == value:
            rows[-1]["covers"].append(role)
        else:
            rows.append({"input":value, "covers":[role]})
    rows.extend([{"input":value,"covers":[role]} for value,role in
                 ((None,"empty"), (1.5,"fraction"), ("abc","text"))])
    for row in rows:
        v = row["input"]
        rule = "invalid" if type(v) is not int else "inside" if low <= v <= high else "outside"
        refs = spec["sources"]
        keys = ["actor","action","unit",rule]
        if rule != "invalid":
            keys += ["minimum","maximum"]
        row.update(id=spec["id"]+"-"+row["covers"][0], rule=rule,
                   expected=spec["outcomes"][rule],
                   sources=list(dict.fromkeys(s for k in keys for s in refs[k])),
                   state="not_run")
    return {"requirement":spec["id"], "revision":spec["revision"], "topic":spec["topic"],
            "actor":spec["actor"], "action":spec["action"], "unit":quantity["unit"],
            "cases":rows}


def review(expected, actual):
    require(type(actual) is dict and type(actual.get("cases")) is list, "Missing cases")
    by_id = {}
    for case in actual["cases"]:
        require(type(case) is dict and code(case.get("id")) and case["id"] not in by_id,
                "Invalid or duplicate case ID")
        by_id[case["id"]] = case
    changed = differences({k:v for k,v in expected.items() if k!="cases"},
                          {k:v for k,v in actual.items() if k!="cases"})
    for row in expected["cases"]:
        key = row["id"]
        if key not in by_id:
            changed.append("missing:"+key)
        else:
            changed.extend(differences(row, by_id.pop(key), key))
    changed.extend("extra:"+key for key in sorted(by_id))
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes")
    parser.add_argument("draft", nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft-out")
    mode.add_argument("--out")
    mode.add_argument("--review")
    args = parser.parse_args()
    try:
        require(bool(args.draft) != bool(args.draft_out), "Give an existing draft or --draft-out")
        spec = specification(read(args.notes))
        if args.draft_out:
            emit(spec, args.draft_out)
            return 0
        diff = differences(spec, read(args.draft))
        if diff:
            emit({"result":"spec_review_required","fields":diff}, None)
            return 1
        expected = design(spec)
        if args.review:
            changed = review(expected, read(args.review))
            emit({"result":"review_required" if changed else "plan_matches",
                  "changes":changed, "executed":False}, None)
            return int(bool(changed))
        emit(expected, args.out)
        return 0
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
