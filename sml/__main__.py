"""sml: Speak My Language CLI.

    python -m sml validate
    python -m sml run   --model claude-opus-5-5     # answer every question
    python -m sml judge --model claude-opus-5-5     # score the answers
    python -m sml board                             # rebuild the leaderboard
    python -m sml all   --model claude-opus-5-5     # run + judge + board
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import board, dataset, judge, providers

ROOT = dataset.ROOT
ANSWERS = ROOT / "results" / "answers"
JUDGMENTS = ROOT / "results" / "judgments"


def load_models() -> dict:
    return {m["name"]: m for m in json.loads((ROOT / "models.json").read_text(encoding="utf-8"))}


def read_jsonl(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return {r["id"]: r for r in recs}


def append_jsonl(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def parallel(fn, todo, workers):
    """Run fn over todo, yielding results as they finish; errors are reported, not fatal."""
    failed = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(fn, it): it for it in todo}
        for fut in as_completed(futures):
            it = futures[fut]
            try:
                yield fut.result()
            except Exception as e:  # keep going; rerun resumes the missing ones
                failed += 1
                print(f"  ✗ {it['id']}: {e}", file=sys.stderr)
    if failed:
        print(f"{failed} failed — run the same command again to retry them.", file=sys.stderr)


def cmd_validate(_args) -> int:
    items = dataset.load()
    errors = dataset.validate(items)
    for e in errors:
        print("✗", e)
    if not errors:
        cats = {}
        for it in items:
            cats[it["category"]] = cats.get(it["category"], 0) + 1
        print(f"✓ {len(items)} questions OK —", ", ".join(f"{k}: {v}" for k, v in cats.items()))
    return 1 if errors else 0


def cmd_run(args) -> int:
    models = load_models()
    if args.model not in models:
        print(f"unknown model '{args.model}'. Add it to models.json. Known: {', '.join(models)}")
        return 1
    cfg = models[args.model]
    out = ANSWERS / f"{args.model}.jsonl"
    done = read_jsonl(out)
    todo = [it for it in dataset.load() if it["id"] not in done][: args.limit]
    print(f"{args.model}: {len(todo)} to answer ({len(done)} already done)")

    def one(it):
        a = providers.ask(cfg, it["prompt"])
        return {"id": it["id"], "category": it["category"], **a}

    for rec in parallel(one, todo, args.workers):
        append_jsonl(out, rec)
        print(f"  ✓ {rec['id']}" + (" (refused)" if rec["refused"] else ""))
    return 0


def cmd_judge(args) -> int:
    answers = read_jsonl(ANSWERS / f"{args.model}.jsonl")
    if not answers:
        print(f"no answers for '{args.model}' — run `python -m sml run --model {args.model}` first")
        return 1
    out = JUDGMENTS / f"{args.model}.jsonl"
    done = read_jsonl(out)
    items = {it["id"]: it for it in dataset.load()}
    todo = [items[i] for i in answers if i in items and i not in done][: args.limit]
    print(f"judging {args.model} with {args.judge}: {len(todo)} to score")

    def one(it):
        a = answers[it["id"]]
        j = judge.score(it, a, args.judge)
        return {"id": it["id"], "category": it["category"], "refused": a["refused"],
                "judge": args.judge, "judgment": j}

    for rec in parallel(one, todo, args.workers):
        append_jsonl(out, rec)
        print(f"  ✓ {rec['id']}: {judge.item_score(rec['judgment']):.0f}")
    return 0


def cmd_board(_args) -> int:
    print(board.write())
    return 0


def cmd_all(args) -> int:
    return cmd_run(args) or cmd_judge(args) or cmd_board(args)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # Arabic output on Windows consoles
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="sml", description="Gulf Arabic LLM benchmark")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="check data/questions.jsonl")
    sub.add_parser("board", help="rebuild the leaderboard")
    for name in ("run", "judge", "all"):
        sp = sub.add_parser(name)
        sp.add_argument("--model", required=True, help="a name from models.json")
        sp.add_argument("--judge", default=judge.DEFAULT_JUDGE, help="judge model ('mock' for testing)")
        sp.add_argument("--workers", type=int, default=4)
        sp.add_argument("--limit", type=int, default=None, help="only the first N pending questions")
    args = p.parse_args()
    return {"validate": cmd_validate, "run": cmd_run, "judge": cmd_judge,
            "board": cmd_board, "all": cmd_all}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
