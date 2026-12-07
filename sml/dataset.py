"""Load and validate the question set."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "data" / "questions.jsonl"

CATEGORIES = {
    "fahm": "فهم اللهجة",
    "rad": "الرد باللهجة",
    "amthal": "الأمثال",
    "thaqafa": "الثقافة والعادات",
    "khadamat": "الخدمات والحياة اليومية",
    "mix": "الكلام المخلوط والعربيزي",
    "kitaba": "الكتابة باللهجة",
    "fakh": "أسئلة فخ (الهلوسة)",
}
DIALECTS = {"najdi", "hijazi", "kuwaiti", "emirati", "gulf", "saudi"}
REQUIRED = {"id", "category", "dialect", "target_dialect", "prompt", "expected"}


def load(path: Path = QUESTIONS) -> list[dict]:
    items = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"line {n}: invalid JSON ({e})") from e
    return items


def validate(items: list[dict]) -> list[str]:
    errors, seen = [], set()
    for it in items:
        qid = it.get("id", "?")
        missing = REQUIRED - it.keys()
        if missing:
            errors.append(f"{qid}: missing fields {sorted(missing)}")
            continue
        if qid in seen:
            errors.append(f"{qid}: duplicate id")
        seen.add(qid)
        if not qid.startswith(it["category"] + "-"):
            errors.append(f"{qid}: id must start with '{it['category']}-'")
        if it["category"] not in CATEGORIES:
            errors.append(f"{qid}: unknown category '{it['category']}'")
        if it["dialect"] not in DIALECTS:
            errors.append(f"{qid}: unknown dialect '{it['dialect']}'")
        if it["target_dialect"] is not None and it["target_dialect"] not in DIALECTS:
            errors.append(f"{qid}: unknown target_dialect '{it['target_dialect']}'")
        if not isinstance(it["expected"], list) or not it["expected"]:
            errors.append(f"{qid}: 'expected' must be a non-empty list")
        if not str(it["prompt"]).strip():
            errors.append(f"{qid}: empty prompt")
    return errors
