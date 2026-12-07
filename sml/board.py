"""Aggregate judgments into a leaderboard (Markdown + JSON) and refresh README."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .dataset import CATEGORIES, ROOT
from .judge import item_score

JUDGMENTS = ROOT / "results" / "judgments"
START, END = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"


def collect() -> list[dict]:
    rows = []
    for f in sorted(JUDGMENTS.glob("*.jsonl")):
        recs = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        if not recs:
            continue
        by_cat: dict[str, list[float]] = {}
        for r in recs:
            by_cat.setdefault(r["category"], []).append(item_score(r["judgment"]))
        all_scores = [s for v in by_cat.values() for s in v]
        rows.append({
            "model": f.stem,
            "overall": round(sum(all_scores) / len(all_scores), 1),
            "n": len(recs),
            "refusals": sum(1 for r in recs if r.get("refused")),
            "categories": {c: round(sum(v) / len(v), 1) for c, v in by_cat.items()},
        })
    return sorted(rows, key=lambda r: r["overall"], reverse=True)


def to_markdown(rows: list[dict]) -> str:
    if not rows:
        return "_لا توجد نتائج بعد — No results yet._"
    cats = [c for c in CATEGORIES if any(c in r["categories"] for r in rows)]
    head = ["#", "النموذج / Model", "**المجموع**"] + [CATEGORIES[c] for c in cats] + ["أسئلة"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    for i, r in enumerate(rows, 1):
        cells = [medals.get(i, str(i)), f"`{r['model']}`", f"**{r['overall']}**"]
        cells += [str(r["categories"].get(c, "—")) for c in cats]
        cells.append(str(r["n"]))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write() -> str:
    rows = collect()
    md = to_markdown(rows)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "leaderboard.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "leaderboard.md").write_text(md + "\n", encoding="utf-8")
    readme = ROOT / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        if START in text and END in text:
            text = re.sub(re.escape(START) + ".*?" + re.escape(END),
                          lambda _: f"{START}\n{md}\n{END}", text, flags=re.S)
            readme.write_text(text, encoding="utf-8")
    return md
