# Reference solution for task m18-t1
# Run from the project root:  python solutions/m18/t1_llm.py

"""Provider-agnostic LLM helper for Python Lab for PPC."""
import json
import os
import re
import sys
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DEFAULT_MODELS = {"anthropic": "claude-haiku-5-5", "openai": "gpt-5.5", "fake": "fake-model"}
# USD per million tokens (input, output). Check the providers' pricing pages and update.
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0), "fake-model": (0.0, 0.0)}
FAKE_RESPONDER = None          # tests can set a function: prompt -> text


@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int

    @property
    def cost_usd(self) -> float:
        p_in, p_out = PRICES.get(self.model, (0.0, 0.0))
        return self.input_tokens / 1e6 * p_in + self.output_tokens / 1e6 * p_out


def ask(prompt: str, *, system: str = "", provider: str | None = None, model: str | None = None,
        max_tokens: int = 2000) -> LLMResult:
    provider = provider or os.getenv("LLM_PROVIDER", "anthropic")
    model = model or os.getenv("LLM_MODEL") or DEFAULT_MODELS[provider]

    if provider == "fake":
        text = FAKE_RESPONDER(prompt) if FAKE_RESPONDER else "- Fake insight 1\n- Fake insight 2\n- Fake insight 3"
        return LLMResult(text, model, len(prompt) // 4, len(text) // 4)

    if provider == "anthropic":
        from anthropic import Anthropic
        resp = Anthropic(max_retries=5).messages.create(
            model=model, max_tokens=max_tokens, system=system,
            messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in resp.content if b.type == "text")
        return LLMResult(text, model, resp.usage.input_tokens, resp.usage.output_tokens)

    if provider == "openai":
        from openai import OpenAI
        resp = OpenAI(max_retries=5).responses.create(
            model=model, instructions=system or None, input=prompt, max_output_tokens=max_tokens)
        return LLMResult(resp.output_text, model, resp.usage.input_tokens, resp.usage.output_tokens)

    raise ValueError(f"unknown provider {provider!r}")


def parse_json(text: str):
    match = re.search(r"(\{.*\}|\[.*\])", text, re.S)
    if not match:
        raise ValueError(f"no JSON in model answer: {text[:300]!r}")
    try:
        return json.loads(match.group())
    except json.JSONDecodeError as err:
        raise ValueError(f"invalid JSON ({err}): {text[:300]!r}") from err


def ask_json(prompt: str, **kwargs):
    result = ask(prompt, **kwargs)
    return parse_json(result.text), result


def main() -> None:
    import pandas as pd
    provider = "fake" if "--fake" in sys.argv else None
    df = pd.read_csv("data/desknest_google_ads_daily.csv")
    octo = df[df["date"].str.startswith("2026-10")].groupby("campaign")[["cost", "conversions", "conv_value"]].sum()
    octo["roas"] = octo["conv_value"] / octo["cost"]
    table = octo.round(2).to_csv()
    result = ask(f"<data>\n{table}</data>\n\nWrite exactly three short bullet points with the most "
                 "important insights for the client. Use only numbers from the data.",
                 system="You are a senior PPC analyst writing for a busy e-commerce client.", provider=provider)
    print(result.text)
    print(f"\n{result.model}: {result.input_tokens} in / {result.output_tokens} out tokens · ${result.cost_usd:.5f}")


if __name__ == "__main__":
    main()
