"""Contract for one fictional interview about an inclusive integer range."""
import json
from pathlib import Path
import re
import unicodedata

QUESTIONS = {
    "actor": "请从刚才那次练习说起，是谁发起的？",
    "action": "从开始到看到结果，具体做了什么？",
    "unit": "数量按什么单位计算？怎样算一个？",
    "minimum": "最少能填多少？正好填这个数会怎样？",
    "maximum": "最多能填多少？正好填这个数会怎样？",
    "inside": "填入允许的整数后，能观察到什么结果？",
    "outside": "整数低于下限或高于上限时，各会看到什么？",
    "invalid": "空着不填、填小数、填文字时，各会看到什么？",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Non-finite number")


def read(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(262145)
    require(len(raw) <= 262144, "Use a small classroom file (256 KiB max)")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique,
                      parse_constant=invalid_number)


def string(value):
    return (isinstance(value, str) and bool(value) and value.strip() == value
            and all(not unicodedata.category(c).startswith("C") for c in value))


def code(value):
    return string(value) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", value)


def whole_numbers(quote):
    """Keep integer tokens intact. Never infer bounds from part of a decimal or exponent."""
    text = quote.translate(str.maketrans("－−＋．", "--+."))
    text = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)
    end = -1
    for token in re.finditer(r"\d+(?:[.,]\d+)*(?:[Ee][+-]?\d+)?", text):
        raw = token.group()
        if not re.fullmatch(r"[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+", raw):
            continue
        pos = token.start()
        if pos and text[pos-1] in "+-.":
            if text[pos-1] != "-" or pos-1 != end:
                continue
        if pos and text[pos-1] in "eE" and pos > 1 and text[pos-2].isdigit():
            continue
        end = token.end()
        yield raw.replace(",", "")


def collect(record):
    require(type(record) is dict and set(record) == {"id","revision","topic","respondent","notes"},
            "Check id, revision, topic, respondent and notes")
    require(code(record["id"]) and code(record["revision"]), "Invalid requirement or revision")
    require(string(record["topic"]) and string(record["respondent"]), "Check topic and respondent")
    require(type(record["notes"]) is list, "Notes must be a list")
    seen = set()
    slots = {k: [] for k in QUESTIONS}
    for note in record["notes"]:
        require(type(note) is dict and set(note) == {"id","quote","confirmed","answers"},
                "Each note needs id, quote, confirmed and answers")
        ref = note["id"]
        require(code(ref) and ref not in seen, "Invalid or duplicate source ID")
        seen.add(ref)
        quote = note["quote"]
        require(string(quote) and type(note["confirmed"]) is bool, "Check quote or confirmation")
        values = note["answers"]
        require(type(values) is dict and values.keys() <= QUESTIONS.keys(), "Unknown answer field")
        for field, value in values.items():
            if field in ("minimum", "maximum"):
                require(type(value) is int and value >= 0, "Use nonnegative integer bounds")
                require(str(value) in whole_numbers(quote), f"Number not supported by {ref}")
            else:
                require(string(value) and value in quote, f"Answer not found in {ref}")
            slots[field].append((value, ref, note["confirmed"]))
    facts, gaps = {}, {}
    for k, entries in slots.items():
        if not entries:
            gaps[k] = "未说明"
        elif len({v for v,_,_ in entries}) != 1:
            gaps[k] = "说法不一致"
        elif not all(accepted for _,_,accepted in entries):
            gaps[k] = "待确认"
        else:
            facts[k] = entries[0][0]
    if "minimum" in facts and "maximum" in facts:
        require(facts["minimum"] <= facts["maximum"], "Minimum exceeds maximum")
    return facts, gaps, slots


def specification(record):
    facts, gaps, slots = collect(record)
    require(not gaps, "Unresolved fields: " + ", ".join(gaps))
    return {
        "id": record["id"], "revision": record["revision"], "topic": record["topic"],
        "respondent": record["respondent"], "state": "classroom_draft",
        "actor": facts["actor"], "action": facts["action"],
        "quantity": {"type":"integer", "unit":facts["unit"], "inclusive":True,
                     "minimum":facts["minimum"], "maximum":facts["maximum"]},
        "outcomes": {k:facts[k] for k in ("inside","outside","invalid")},
        "sources": {k:[ref for _,ref,_ in slots[k]] for k in QUESTIONS},
        "quotes": {n["id"]:n["quote"] for n in record["notes"]},
    }


def differences(want, got, path=""):
    """Report field names, including type changes such as an integer turned into true."""
    if type(want) is not type(got):
        return [path or "document"]
    if isinstance(want, dict):
        changes = []
        for key in sorted(want.keys() | got.keys()):
            child = f"{path}.{key}" if path else key
            if key not in want or key not in got:
                changes.append(child)
            else:
                changes.extend(differences(want[key], got[key], child))
        return changes
    if isinstance(want, list):
        if len(want) != len(got):
            return [path]
        return [item for i,(a,b) in enumerate(zip(want,got))
                for item in differences(a,b,f"{path}[{i}]")]
    return [] if want == got else [path]


def emit(value, destination):
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    raw = text.encode("utf8")
    require(len(raw) <= 262144, "Split the lesson before exporting")
    if destination:
        with Path(destination).open("xb") as out:
            out.write(raw)
    else:
        print(text, end="")
