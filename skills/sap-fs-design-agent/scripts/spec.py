"""Write a classroom functional specification or compare it against interview notes."""
import argparse
from lesson import differences, emit, read, specification


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--out")
    mode.add_argument("--review")
    args = parser.parse_args()
    try:
        expected = specification(read(args.notes))
        if args.review:
            changed = differences(expected, read(args.review))
            emit({"result":"review_required" if changed else "fields_match",
                  "fields":changed}, None)
            return int(bool(changed))
        emit(expected, args.out)
        return 0
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
