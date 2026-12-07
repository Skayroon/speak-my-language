"""Model providers: Claude via the Anthropic SDK, everything else via any
OpenAI-compatible endpoint (OpenAI, Gemini, OpenRouter, Groq, Ollama, vLLM...)."""
from __future__ import annotations

import os


class Answer(dict):
    """{"text": str, "refused": bool}"""


def ask(model_cfg: dict, prompt: str) -> Answer:
    kind = model_cfg["provider"]
    if kind == "anthropic":
        return _anthropic(model_cfg, prompt)
    if kind == "openai_compat":
        return _openai_compat(model_cfg, prompt)
    if kind == "mock":
        return Answer(text=f"[mock] {prompt}", refused=False)
    raise ValueError(f"unknown provider '{kind}'")


def _anthropic(cfg: dict, prompt: str) -> Answer:
    import anthropic

    client = anthropic.Anthropic()  # ANTHROPIC_API_KEY or `ant auth login`
    kwargs = {}
    if cfg.get("effort"):
        kwargs["output_config"] = {"effort": cfg["effort"]}
    # No refusal fallbacks here on purpose: the benchmark must measure the
    # model it names, so a refusal is recorded as a refusal.
    resp = client.messages.create(
        model=cfg["model"],
        max_tokens=cfg.get("max_tokens", 16000),
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    )
    if resp.stop_reason == "refusal":
        return Answer(text="", refused=True)
    text = "".join(b.text for b in resp.content if b.type == "text")
    return Answer(text=text, refused=False)


def _openai_compat(cfg: dict, prompt: str) -> Answer:
    from openai import OpenAI

    key_env = cfg.get("api_key_env")
    client = OpenAI(
        base_url=cfg.get("base_url"),
        api_key=os.environ.get(key_env, "none") if key_env else "none",
    )
    resp = client.chat.completions.create(
        model=cfg["model"],
        messages=[{"role": "user", "content": prompt}],
        max_tokens=cfg.get("max_tokens", 4096),
    )
    choice = resp.choices[0]
    return Answer(
        text=choice.message.content or "",
        refused=choice.finish_reason == "content_filter",
    )
