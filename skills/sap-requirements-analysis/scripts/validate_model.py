"""Bill • SAP workshop model checks. Python 3.10+, standard library only."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def text(value, where):
    require(isinstance(value, str) and value.strip() == value and value,
            f"{where}: expected nonempty single-line text without outer spaces")
    require(not any(unicodedata.category(c).startswith("C") or c in "\u2028\u2029"
                    for c in value), f"{where}: unsupported control or hidden character")
    return value


def fields(obj, keys, where):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()),
            f"{where}: expected exactly {keys}")


def reachable(seeds, graph):
    seen = set(seeds)
    todo = list(seeds)
    while todo:
        for target in graph[todo.pop()]:
            if target not in seen:
                seen.add(target)
                todo.append(target)
    return seen


def check(model, lines):
    """Validate a handoff against the exact lines of the supplied practice notes."""
    fields(model, "schema title revision mode status sources lanes steps flows questions proposals", "model")
    require(model["schema"] == "sap-process/public-1", "Unsupported schema")
    text(model["title"], "title")
    require(type(model["revision"]) is int and model["revision"] > 0, "Invalid revision")
    require(model["mode"] in ("as_is", "to_be", "unspecified"), "Invalid mode")
    require(model["status"] != "blocked", "Blocked model: resolve the open decision first")
    require(isinstance(model["proposals"], list), "Expected a list of separate proposals")
    for proposal in model["proposals"]:
        text(proposal, "proposal")

    ids = set()
    index = {}
    for section, keys in (
        ("sources", "id line quote"),
        ("lanes", "id label refs"),
        ("steps", "id kind lane label system refs"),
        ("flows", "id from to label refs"),
        ("questions", "id severity text affects"),
    ):
        items = model[section]
        require(isinstance(items, list) and (items or section == "questions"),
                f"{section}: expected an array, nonempty except for questions")
        index[section] = {}
        for i, obj in enumerate(items, 1):
            fields(obj, keys, f"{section}[{i}]")
            key = text(obj["id"], "id")
            require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,23}", key), "Invalid ID")
            require(key not in ids, f"{key}: duplicate ID")
            ids.add(key)
            index[section][key] = obj

    for key, source in index["sources"].items():
        line = source["line"]
        require(type(line) is int and 1 <= line <= len(lines), f"{key}: missing line")
        require(text(source["quote"], key) == lines[line - 1], f"{key}: quote differs from line {line}")

    def links(values, allowed, where):
        require(isinstance(values, list) and values
                and all(isinstance(v, str) and v in allowed for v in values)
                and len(values) == len(set(values)), f"{where}: missing, duplicate or unknown reference")

    lanes, steps = index["lanes"], index["steps"]
    for name in ("lanes", "steps", "flows"):
        for key, item in index[name].items():
            links(item["refs"], index["sources"], key)
    labels = [text(lane["label"], key) for key, lane in lanes.items()]
    require(len(set(labels)) == len(labels), "Duplicate lane label")
    affected = set()
    for key, question in index["questions"].items():
        text(question["text"], key)
        links(question["affects"], lanes.keys() | steps.keys() | index["flows"].keys(), key)
        require(question["severity"] in ("blocking", "nonblocking"), f"{key}: invalid severity")
        require(question["severity"] != "blocking", f"{key}: blocking question")
        affected.update(question["affects"])
    expected = "ready_for_draft" if model["questions"] else "ready"
    require(model["status"] == expected, f"Expected status {expected}")

    starts, ends, used_lanes = [], [], set()
    for key, step in steps.items():
        text(step["label"], key)
        lane = text(step["lane"], key)
        require(lane in lanes, f"{key}: unknown lane")
        used_lanes.add(lane)
        kind = step["kind"]
        require(kind in ("start", "end", "activity", "decision"), f"{key}: invalid kind")
        system = step["system"]
        if kind in ("start", "end"):
            require(system is None, f"{key}: a boundary cannot name a system")
            (starts if kind == "start" else ends).append(key)
        else:
            require(re.fullmatch(r"[0-9]{2}0", key) and key != "000", f"{key}: use 010, 020, ...")
            if system is None:
                require(key in affected, f"{key}: unknown system needs a question")
            else:
                text(system, key)
                require(any(system in index["sources"][ref]["quote"] for ref in step["refs"]),
                        f"{key}: system name missing from cited lines")
    require(used_lanes == set(lanes), "Unused lane")
    require(len(starts) == 1 and ends, "Expected one start and at least one end")

    adj = {k: [] for k in steps}
    rev = {k: [] for k in steps}
    conditions = {k: set() for k in steps}
    for key, flow in index["flows"].items():
        a, b = text(flow["from"], key), text(flow["to"], key)
        require(a in steps and b in steps and a != b, f"{key}: invalid endpoint")
        require(b not in adj[a], f"{key}: duplicate connection")
        adj[a].append(b)
        rev[b].append(a)
        if steps[a]["kind"] == "decision":
            label = text(flow["label"], key).casefold()
            require(label not in conditions[a], f"{key}: duplicate condition")
            conditions[a].add(label)
        else:
            require(flow["label"] is None, f"{key}: conditions belong on decision exits")
    require(not rev[starts[0]], "Start has an incoming flow")
    for key, step in steps.items():
        degree = len(adj[key])
        if step["kind"] == "decision":
            require(degree >= 2, f"{key}: expected distinct decision exits")
        else:
            require(degree == (0 if key in ends else 1), f"{key}: unexpected outgoing flow count")
    require(reachable(starts, adj) == set(steps), "Unreachable step")
    require(reachable(ends, rev) == set(steps), "Step cannot reach an end")


def load_checked(model_path, notes_path):
    model = json.loads(Path(model_path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    notes = Path(notes_path).read_text(encoding="utf-8-sig").splitlines()
    check(model, notes)
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("notes")
    args = parser.parse_args()
    try:
        model = load_checked(args.model, args.notes)
    except (OSError, ValueError, RecursionError) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 1
    print(json.dumps({"status": model["status"], "revision": model["revision"],
                      "steps": len(model["steps"]), "flows": len(model["flows"]),
                      "open": [q["id"] for q in model["questions"]]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
