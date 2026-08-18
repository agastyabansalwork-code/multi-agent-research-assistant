"""
search_tool.py
Free, keyless web search for the research agents, using the
`duckduckgo-search` package (no API key, no cost — unlike SerpAPI/Tavily
which need paid keys after a free tier).

Falls back to a small static knowledge snapshot if network access to
DuckDuckGo isn't available (e.g. a locked-down sandbox) so the pipeline is
still fully runnable end-to-end for a demo. On a normal laptop with
internet access, the real DuckDuckGo path is used automatically — no code
change needed.
"""

from ddgs import DDGS

# Static fallback so this always demos even with no outbound internet.
# Small, clearly-labelled, topic-agnostic snippets.
_FALLBACK_SNIPPETS = [
    {
        "title": "[offline fallback source]",
        "body": (
            "Live web search was unavailable in this environment, so this is "
            "a placeholder snippet. On a machine with normal internet access, "
            "this function returns real DuckDuckGo search results instead."
        ),
        "href": "https://duckduckgo.com",
    }
]


def search(query: str, max_results: int = 4) -> list[dict]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            if results:
                return results
    except Exception:
        pass
    return _FALLBACK_SNIPPETS


if __name__ == "__main__":
    for r in search("EV charging market size India 2026"):
        print(r.get("title"), "-", r.get("href"))
