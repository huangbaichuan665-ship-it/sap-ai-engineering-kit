"""Create a separate classroom draft after the learner confirms the rule."""
import argparse
from pathlib import Path
from lesson import parse, parse_bytes


def propose(source, destination):
    old=parse(source)
    if old["mode"]!="rows":
        raise ValueError("Nothing to change: this draft already counts cards")
    if destination.suffix.lower()!=".abap":
        raise ValueError("Choose a new .abap file")
    a,b=old["span"]
    draft=old["text"][:a]+"DISTINCT card_id"+old["text"][b:]
    raw=draft.encode("utf-8-sig" if old["bom"] else "utf-8")
    if parse_bytes(raw)["mode"]!="cards":
        raise ValueError("Draft validation failed")
    with destination.open("xb") as f:
        f.write(raw)
    new=parse(destination)
    if new["mode"]!="cards" or new["text"]!=draft:
        raise ValueError("Draft read-back failed; do not rely on the file")
    print(f"Offline draft only. Line {old['line']}: * -> DISTINCT card_id")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("destination",type=Path)
    parser.add_argument("--count-cards",required=True,action="store_true",
                        help="Confirm that repeated card IDs should count once")
    args=parser.parse_args()
    try:
        propose(args.source,args.destination)
    except (ValueError,OSError) as error:
        parser.error(str(error))
