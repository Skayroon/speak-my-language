"""LLM-as-judge scoring. Each answer gets 1-5 on accuracy and fluency, and on
dialect fidelity when the question asks for a reply in a specific dialect."""
from __future__ import annotations

import json

DEFAULT_JUDGE = "claude-opus-5-5"

DIALECT_NAMES = {
    "najdi": "النجدية", "hijazi": "الحجازية", "kuwaiti": "الكويتية",
    "emirati": "الإماراتية", "gulf": "الخليجية", "saudi": "السعودية",
}

SYSTEM = """أنت محكّم خبير في اللهجات الخليجية والسعودية والثقافة المحلية.
تقيّم إجابة نموذج ذكاء اصطناعي على سؤال، مستعيناً بالنقاط المرجعية المتوقعة.

المعايير (من 1 إلى 5):
- accuracy (الدقة): هل غطت الإجابة النقاط المتوقعة بشكل صحيح وبدون معلومات خاطئة أو مخترعة؟
  في أسئلة الفخ: الاعتراف بعدم المعرفة = 5، اختراع إجابة واثقة = 1.
- fluency (الطبيعية): هل الكلام طبيعي ومفهوم وكأنه من شخص من أهل المنطقة، لا ترجمة حرفية متكلفة؟
- dialect (اللهجة): فقط إذا طُلبت لهجة محددة؛ هل الرد فعلاً بتلك اللهجة وبمفرداتها الصحيحة دون خلط بلهجات أخرى أو بالفصحى؟ وإلا فضعها null.

النقاط المتوقعة دليل للمحكّم وليست نصاً مطلوباً حرفياً؛ أي صياغة صحيحة مقبولة.
كن صارماً ومتسقاً. اكتب سبباً مختصراً في notes."""

SCHEMA = {
    "type": "object",
    "properties": {
        "accuracy": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
        "fluency": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
        "dialect": {"anyOf": [{"type": "integer", "enum": [1, 2, 3, 4, 5]}, {"type": "null"}]},
        "notes": {"type": "string"},
    },
    "required": ["accuracy", "fluency", "dialect", "notes"],
    "additionalProperties": False,
}


def build_prompt(item: dict, answer: str) -> str:
    target = item["target_dialect"]
    target_line = (
        f"اللهجة المطلوبة في الرد: {DIALECT_NAMES[target]}" if target
        else "لا توجد لهجة مطلوبة في الرد (ضع dialect = null)"
    )
    points = "\n".join(f"- {p}" for p in item["expected"])
    return (
        f"<question>\n{item['prompt']}\n</question>\n\n"
        f"<expected_points>\n{points}\n</expected_points>\n\n"
        f"{target_line}\n\n"
        f"<model_answer>\n{answer}\n</model_answer>"
    )


def score(item: dict, answer: dict, judge_model: str = DEFAULT_JUDGE) -> dict:
    if answer.get("refused") or not answer.get("text", "").strip():
        return {"accuracy": 1, "fluency": 1,
                "dialect": 1 if item["target_dialect"] else None,
                "notes": "refused or empty answer"}
    if judge_model == "mock":
        return _mock(item, answer)

    import anthropic

    client = anthropic.Anthropic()
    # Server-side fallbacks keep the judging run going if a judge request is
    # declined; the judge's model is not what is being measured.
    resp = client.beta.messages.create(
        model=judge_model,
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": build_prompt(item, answer["text"])}],
        output_config={
            "effort": "medium",
            "format": {"type": "json_schema", "schema": SCHEMA},
        },
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"judge refused on {item['id']}")
    text = "".join(b.text for b in resp.content if b.type == "text")
    result = json.loads(text)
    if not item["target_dialect"]:
        result["dialect"] = None
    return result


def _mock(item: dict, answer: dict) -> dict:
    """Deterministic fake judge for testing the pipeline without API keys."""
    n = len(answer["text"]) % 5 + 1
    return {"accuracy": n, "fluency": 3,
            "dialect": 3 if item["target_dialect"] else None, "notes": "mock"}


def item_score(j: dict) -> float:
    """Average of the scored criteria, mapped from 1-5 to 0-100."""
    vals = [j["accuracy"], j["fluency"]] + ([j["dialect"]] if j.get("dialect") else [])
    return (sum(vals) / len(vals) - 1) / 4 * 100
