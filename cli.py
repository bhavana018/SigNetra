import argparse
import json
import os
import sys

from sigcore.analyze import analyze_file


def main():
    ap = argparse.ArgumentParser(description="SigNetra CLI")
    ap.add_argument("command", choices=["analyze"])
    ap.add_argument("file")
    ap.add_argument("--json", required=True, help="output result JSON")
    ap.add_argument("--analyst", default="cli")
    ap.add_argument("--case", default="default_case")
    a = ap.parse_args()
    if not os.path.exists(a.file):
        sys.exit(f"File not found: {a.file}")
    res, plots, steps = analyze_file(a.file, analyst=a.analyst, case_id=a.case)
    with open(a.json, "w", encoding="utf-8") as f:
        f.write(res.to_json())
    for s in steps:
        print(f"{s['step']:>2}. {s['name']:<18} {s['key']}  ({s['ms']} ms)")
    sig = res.signals[0]
    print("\nMode:", sig.mode.label if sig.mode else "-")
    print("Check:", sig.verification.tier, "passed" if sig.verification.passed else "not passed", "-", sig.verification.detail)
    if sig.text:
        print("\nDecoded text (first 300 chars):\n" + sig.text[:300])


if __name__ == "__main__":
    main()
