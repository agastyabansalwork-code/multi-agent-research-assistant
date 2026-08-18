"""
llm_client.py
A tiny, swappable LLM client so the rest of the codebase never talks to a
specific provider directly — it just calls `llm.generate(prompt)`.

Two backends, both free:

1. OLLAMA (recommended real backend — run this locally):
   - Install Ollama from https://ollama.com (free, open-source, runs models
     on your own machine, no API key, no per-token cost).
   - Pull a small free model, e.g.:  `ollama pull llama3.2`
   - Set env var LLM_BACKEND=ollama before running the app.
   - This client then POSTs to http://localhost:11434/api/generate.

2. TEMPLATE (fallback, used automatically if Ollama isn't reachable):
   - A lightweight, deterministic, rule-based responder. It exists ONLY so
     this project runs end-to-end in environments with no local LLM
     available (e.g. a sandbox with no internet access to download model
     weights). It is clearly a stand-in, not a real generative model, and
     is labelled as such in every output it produces.

Why this matters for the interview: the actual engineering artifact here
is the AGENT GRAPH (planner -> researchers -> synthesizer) and how state
flows between nodes — not which specific LLM is plugged in underneath.
Swapping backends is a one-line env var change and touches zero agent logic.
"""

import os
import json
import urllib.request
import urllib.error

LLM_BACKEND = os.environ.get("LLM_BACKEND", "template")  # "ollama" or "template"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")


class LLMClient:
    def __init__(self, backend: str = LLM_BACKEND):
        self.backend = backend
        self.active_backend = backend  # may fall back at call time

    def generate(self, prompt: str, max_tokens: int = 400) -> str:
        if self.backend == "ollama":
            result = self._call_ollama(prompt)
            if result is not None:
                self.active_backend = "ollama"
                return result
            # Ollama unreachable -> fall back gracefully rather than crashing
            self.active_backend = "template (ollama unreachable)"
            return self._template_fallback(prompt)
        else:
            self.active_backend = "template"
            return self._template_fallback(prompt)

    def _call_ollama(self, prompt: str):
        payload = json.dumps({
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(
            OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("response", "").strip()
        except (urllib.error.URLError, TimeoutError, ConnectionRefusedError, OSError):
            return None

    def _template_fallback(self, prompt: str) -> str:
        """
        Deterministic, no-model fallback. Not an LLM — a clearly-labelled
        placeholder so the pipeline is runnable without any model download.
        """
        return (
            "[TEMPLATE FALLBACK — no local LLM connected] "
            "This node received the following prompt and would normally "
            "return a generated analysis here:\n---\n"
            f"{prompt[:300]}{'...' if len(prompt) > 300 else ''}\n---\n"
            "Connect Ollama (see README) to replace this with a real "
            "generated response."
        )


if __name__ == "__main__":
    client = LLMClient()
    print(client.generate("Summarize the market for electric bicycles in India."))
    print("Backend used:", client.active_backend)
