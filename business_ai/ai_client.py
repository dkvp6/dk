import json
import os
import logging
from typing import Any, Dict

import requests


logger = logging.getLogger(__name__)


def _call_openai(prompt: str) -> str:
    """Call OpenAI Chat Completions API and return the model's text response."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")

    # Prefer new SDK if available, else fall back to HTTP
    try:
        from openai import OpenAI  # type: ignore

        client = OpenAI(
            api_key=api_key,
            base_url=os.getenv("OPENAI_BASE_URL") or None,
        )
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        system = (
            "You are a concise retail business analyst. Return JSON only, no prose."
        )
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        # Some SDK versions support response_format={"type": "json_object"}
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.2,
                response_format={"type": "json_object"},
            )
        except Exception:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.2,
            )
        return response.choices[0].message.content or "{}"
    except Exception as e:  # pragma: no cover - broad fallback
        logger.warning("OpenAI SDK path failed, using HTTP fallback: %s", e)
        # HTTP fallback
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a concise retail business analyst. Return JSON only, no prose."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        resp = requests.post(f"{base_url}/chat/completions", headers=headers, json=body, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


def _call_ollama(prompt: str) -> str:
    """Call a local Ollama server and return the model's text response."""
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2")
    body = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        # n_ctx and options can be tuned if needed
    }
    resp = requests.post(f"{base_url}/api/generate", json=body, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", "{}")


def _heuristic_fallback(sales_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Simple rule-based insights when no model is configured."""
    daily = sales_payload.get("daily", [])
    total_revenue = sum(d.get("revenue", 0) for d in daily)
    total_orders = sum(d.get("count", 0) for d in daily)

    best = sales_payload.get("best_sellers", [])[:5]
    worst = sales_payload.get("low_sellers", [])[:5]

    growth = sales_payload.get("growth", {})

    return {
        "summary": (
            f"In the recent period, revenue was {total_revenue:.2f} across "
            f"{total_orders} orders. Revenue growth: {growth.get('d30_vs_prev_d30', 0):.1f}%."
        ),
        "best_sellers": best,
        "low_sellers": worst,
        "growth": growth,
        "recommendations": {
            "pricing": [
                "Consider small price tests on top sellers to probe price elasticity.",
            ],
            "discounts": [
                "Offer targeted discounts on slow-movers to stimulate demand.",
            ],
            "stock": [
                "Replenish inventory for best-sellers and reduce overstock on laggards.",
            ],
        },
    }


def get_ai_insights(sales_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Generate insights via OpenAI or Ollama. Falls back to heuristics.

    Returns a Python dict with keys: summary, best_sellers, low_sellers, growth, recommendations.
    """
    prompt = (
        "You are an AI business analyst for a small retail shop. "
        "Given structured sales aggregates, produce a JSON object with keys: \n"
        "- summary: short paragraph\n"
        "- best_sellers: array of {name, count, revenue}\n"
        "- low_sellers: array of {name, count, revenue}\n"
        "- growth: { d7_vs_prev_d7, d30_vs_prev_d30, m3_vs_prev_m3 } as percentages\n"
        "- recommendations: { pricing: [..], discounts: [..], stock: [..] }\n\n"
        "Keep it pragmatic, concise, and actionable. \n"
        "Data: \n" + json.dumps(sales_payload)
    )

    try:
        if os.getenv("OPENAI_API_KEY"):
            text = _call_openai(prompt)
        else:
            # Try Ollama (if running); if it fails, go heuristic
            try:
                text = _call_ollama(prompt)
            except Exception as ollama_err:  # pragma: no cover
                logger.warning("Ollama call failed: %s", ollama_err)
                return _heuristic_fallback(sales_payload)

        # Parse JSON response
        text = text.strip()
        # Some models may wrap JSON in code fences
        if text.startswith("```)" ):
            # defensive fix for odd prefixes
            text = text.lstrip("`\n ")
        if text.startswith("```"):
            text = text.strip("`")
            if text.startswith("json"):
                text = text[4:]
        data = json.loads(text)
        # Minimal shape validation
        if not isinstance(data, dict):
            raise ValueError("Model did not return a JSON object")
        return data
    except Exception as e:  # pragma: no cover
        logger.warning("AI provider failed, using heuristic fallback: %s", e)
        return _heuristic_fallback(sales_payload)
