import json
import urllib.request
import urllib.parse
from tools.base import Tool


class Wikipedia(Tool):
    BASE_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"

    @property
    def name(self) -> str:
        return "Wikipedia"

    @property
    def description(self) -> str:
        return (
            "Looks up a topic on Wikipedia and returns a summary. "
            "Input should be a topic or entity name like 'Python (programming language)' or 'Albert Einstein'. "
            "Use this for factual information about well-known topics, people, places, or concepts."
        )

    def run(self, input_text: str) -> str:
        topic = input_text.strip()
        if not topic:
            return "Error: Empty topic."

        encoded = urllib.parse.quote(topic.replace(" ", "_"))
        url = f"{self.BASE_URL}{encoded}"

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "ReActAgent/1.0 (educational project)"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            title = data.get("title", topic)
            extract = data.get("extract", "")

            if not extract:
                return f"No Wikipedia article found for '{topic}'."

            if len(extract) > 1500:
                extract = extract[:1500] + "..."

            return f"**{title}**\n\n{extract}"

        except urllib.error.HTTPError as e:
            if e.code == 404:
                return f"No Wikipedia article found for '{topic}'. Try a different search term."
            return f"Wikipedia API error: HTTP {e.code}"
        except Exception as e:
            return f"Wikipedia lookup failed: {type(e).__name__}: {e}"
