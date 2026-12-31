"""Trace the classroom counter in a local file. No connection or evaluation."""
import argparse
import json
from lesson import parse, calculate

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("report")
args=parser.parse_args()
try:
    code=parse(args.report)
except (OSError,ValueError) as error:
    parser.error(str(error))
result={k:code[k] for k in ("report","table","line","mode")}
result["counterexample"]={"rows":["A","A","B"],"simulated":calculate(code["mode"],["A","A","B"])}
result["scope"]="offline exercise only"
print(json.dumps(result,indent=2))
