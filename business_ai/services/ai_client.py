import os
import json
from typing import Dict, Any, Optional

# Try OpenAI first, fallback to Ollama via requests

class AIClient:
    def __init__(self,
                 openai_api_key: Optional[str] = None,
                 openai_model: str = 'gpt-4o-mini',
                 ollama_base_url: str = 'http://localhost:11434',
                 ollama_model: str = 'llama3.1') -> None:
        self.openai_api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        self.openai_model = openai_model
        self.ollama_base_url = ollama_base_url.rstrip('/')
        self.ollama_model = ollama_model
        self._init_openai()

    def _init_openai(self) -> None:
        try:
            from openai import OpenAI  # type: ignore
            if self.openai_api_key:
                self._openai_client = OpenAI(api_key=self.openai_api_key)
            else:
                self._openai_client = None
        except Exception:
            self._openai_client = None

    def analyze(self, payload: Dict[str, Any]) -> str:
        prompt = self._build_prompt(payload)
        # Try OpenAI
        if getattr(self, '_openai_client', None):
            try:
                res = self._openai_client.chat.completions.create(
                    model=self.openai_model,
                    messages=[
                        {"role": "system", "content": "You are a retail analytics expert. Provide concise, actionable insights with bullet points and short paragraphs."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                )
                content = res.choices[0].message.content
                if content:
                    return content
            except Exception:
                pass
        # Fallback to Ollama
        try:
            import requests  # type: ignore
            resp = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={"model": self.ollama_model, "prompt": prompt, "stream": False},
                timeout=60,
            )
            if resp.ok:
                data = resp.json()
                if isinstance(data, dict) and 'response' in data:
                    return data['response']
                # Some ollama versions return full text in 'response'
                return json.dumps(data)
        except Exception:
            pass
        # Last resort: minimal heuristic message
        return "Insufficient AI backend configured. Set OPENAI_API_KEY or run Ollama locally."

    def _build_prompt(self, payload: Dict[str, Any]) -> str:
        return (
            "Analyze the following retail sales data and produce: \n"
            "- Best-selling and low-selling products\n"
            "- Profit trends over time (daily/weekly/monthly)\n"
            "- Suggestions for pricing, discounting, or stock optimization\n"
            "- Overall sales growth/decline percentages.\n\n"
            "Respond with clear headings and bullet points.\n\n"
            f"DATA:\n{json.dumps(payload, indent=2)}"
        )
