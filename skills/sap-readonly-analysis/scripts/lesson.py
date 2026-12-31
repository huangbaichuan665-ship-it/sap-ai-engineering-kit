"""A tiny, deliberately closed classroom grammar. Does not execute ABAP."""
import re
from pathlib import Path

PATTERN = re.compile(
    r"\s*REPORT\s+(?P<report>[zy]demo_[a-z][a-z0-9_]{0,15})\s*\."
    r"\s*SELECT\s+COUNT\(\s+(?P<term>\*|DISTINCT\s+card_id)\s+\)"
    r"\s+FROM\s+(?P<table>[zy]demo_[a-z][a-z0-9_]{0,15})"
    r"\s+INTO\s+@DATA\(card_count\)\s*\."
    r"\s*WRITE\s+card_count\s*\.\s*",re.ASCII|re.I)


def parse(path):
    with Path(path).open("rb") as f:
        raw=f.read(16385)
    return parse_bytes(raw)


def parse_bytes(raw):
    if len(raw)>16384 or b"\x00" in raw:
        raise ValueError("Use only the small UTF-8 classroom report")
    text=raw.decode("utf-8-sig")
    masked=[]
    for line in text.split("\n"):
        # In this grammar only full-line star comments and double-quote comments exist.
        pos=0 if line.startswith("*") else line.find('"')
        masked.append(line if pos<0 else line[:pos]+" "*(len(line)-pos))
    m=PATTERN.fullmatch("\n".join(masked))
    if m is None:
        raise ValueError("Outside this exercise: expected REPORT, COUNT, WRITE only")
    return {
        "report":m["report"].upper(), "table":m["table"].upper(),
        "mode":"rows" if m["term"]=="*" else "cards",
        "line":text.count("\n",0,m.start("term"))+1,
        "span":m.span("term"), "text":text, "bom":raw.startswith(b"\xef\xbb\xbf"),
    }


def calculate(mode, rows):
    if mode not in ("rows","cards"):
        raise ValueError("Unknown mode")
    return len(rows) if mode=="rows" else len(set(rows))
