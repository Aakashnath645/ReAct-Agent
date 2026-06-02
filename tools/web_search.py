from tools.base import Tool


class WebSearch(Tool):
    @property
    def name(self) -> str:
        return "WebSearch"

    @property
    def description(self) -> str:
        return (
            "Searches the web using DuckDuckGo and returns top results. "
            "Input should be a search query string. "
            "Use this when you need current information, facts, or data you don't know."
        )

    def run(self, input_text: str) -> str:
        from ddgs import DDGS

        query = input_text.strip()
        if not query:
            return "Error: Empty search query."

        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=5))

            if not results:
                return f"No results found for: '{query}'"

            formatted = []
            for i, r in enumerate(results, 1):
                title = r.get("title", "No title")
                body = r.get("body", "No snippet")
                href = r.get("href", "")
                formatted.append(f"{i}. **{title}**\n   {body}\n   Source: {href}")

            return "\n\n".join(formatted)

        except Exception as e:
            return f"Search failed: {type(e).__name__}: {e}"
