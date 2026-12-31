"""Turn a fictional lesson into a focused interview guide. No answer inference."""
import argparse
from lesson import QUESTIONS, collect, emit, read


def guide(record):
    facts, gaps, slots = collect(record)
    follow_up = []
    for key, reason in gaps.items():
        follow_up.append({"field": key, "reason": reason, "ask": QUESTIONS[key],
                          "check_notes": [ref for _,ref,_ in slots[key]]})
    return {
        "id": record["id"], "revision": record["revision"],
        "topic": record["topic"], "ask_whom": record["respondent"],
        "opening": "能带我回顾一次完整练习吗？从哪里开始，最后看到了什么？",
        "recorded": {key: {"value": value, "sources": [s for _,s,_ in slots[key]]}
                     for key,value in facts.items()},
        "questions": follow_up,
        "read_back": "请举一个刚好允许和一个刚好不允许的例子，看看我有没有听错。",
        "next": "ask_again" if gaps else "review_meaning",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes")
    parser.add_argument("--out")
    args = parser.parse_args()
    try:
        emit(guide(read(args.notes)), args.out)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
