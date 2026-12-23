"""Command-line interface. Most results are JSON; plot-paired returns SVG."""
import argparse
import csv
import json
import sys

from .core import cronbach_alpha, describe, paired_change, pearson, reliable_change, score_row
from .io import numeric_columns, read_csv, validate_ids
from .visual import paired_svg


def parser():
    p = argparse.ArgumentParser(description="Local psychology research toolkit (not for diagnosis)")
    sub = p.add_subparsers(dest="command", required=True)
    for command, help_text in [
        ("describe", "Summarize numeric columns"),
        ("score", "Score a user-defined scale"),
        ("alpha", "Compute raw Cronbach alpha"),
        ("correlate", "Compute pairwise Pearson correlation"),
        ("paired", "Describe matched before/after changes"),
        ("plot-paired", "Create an aggregate SVG chart"),
    ]:
        q = sub.add_parser(command, help=help_text)
        q.add_argument("csv")
        if command in {"describe", "score", "alpha"}:
            q.add_argument("--columns", nargs="+", required=True)
        else:
            q.add_argument("--columns", nargs=2, required=True)
        if command in {"score", "alpha"}:
            q.add_argument("--low", type=float, required=True)
            q.add_argument("--high", type=float, required=True)
            q.add_argument("--reverse", nargs="*", default=[])
        if command == "score":
            q.add_argument("--min-answered", type=int)
        if command in {"paired", "plot-paired"}:
            q.add_argument("--id", required=True, help="Unique code per row")
        if command == "plot-paired":
            q.add_argument("--language", choices=["en", "mn"], default="en")
    r = sub.add_parser("reliable-change", help="Illustrative 95%% reliable-change check")
    r.add_argument("before", type=float)
    r.add_argument("after", type=float)
    r.add_argument("sem_before", type=float)
    r.add_argument("sem_after", type=float)
    return p


def run(args):
    if args.command == "reliable-change":
        return reliable_change(args.before, args.after, args.sem_before, args.sem_after)
    fields, rows = read_csv(args.csv)
    columns = numeric_columns(fields, rows, args.columns)
    if args.command == "describe":
        return {name: describe(col) for name, col in zip(args.columns, columns)}
    if args.command == "correlate":
        return pearson(*columns)
    if args.command in {"paired", "plot-paired"}:
        validate_ids(fields, rows, args.id)
        summary = paired_change(*columns)
        return paired_svg(summary, args.language) if args.command == "plot-paired" else summary
    if len(set(args.reverse)) != len(args.reverse) or any(c not in args.columns for c in args.reverse):
        raise ValueError("Reverse-coded items must be distinct selected columns")
    reverse = [args.columns.index(c) for c in args.reverse]
    scored = [score_row(row, args.low, args.high, reverse, getattr(args, "min_answered", None))
              for row in zip(*columns)]
    if args.command == "alpha":
        return cronbach_alpha([r["items_scored"] for r in scored])
    return {"row_count": len(rows), "scoring": "Row order preserved; missing items not imputed",
            "rows": [{"row": i, **{k: v for k, v in r.items() if k != "items_scored"}}
                     for i, r in enumerate(scored, 1)]}


def main(argv=None):
    try:
        args = parser().parse_args(argv)
        result = run(args)
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
