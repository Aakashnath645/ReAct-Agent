import json
import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from src.config import AgentConfig, DEFAULT_CONFIG


@dataclass
class MemoryEntry:
    content: str
    metadata: dict = field(default_factory=dict)
    entry_id: str = ""


class ShortTermMemory:
    """Sliding window of recent conversation turns.

    Keeps the last N turns in a list. When the window is full,
    the oldest turn is dropped. This is the agent's "working memory."
    """

    def __init__(self, max_size: int = 20):
        self._max_size = max_size
        self._messages: list[dict] = []

    def add(self, role: str, content: str):
        self._messages.append({"role": role, "content": content})
        if len(self._messages) > self._max_size:
            self._messages.pop(0)

    def get_messages(self) -> list[dict]:
        return list(self._messages)

    def clear(self):
        self._messages.clear()

    @property
    def size(self) -> int:
        return len(self._messages)


class LongTermMemory:
    """Vector-based long-term memory using ChromaDB.

    Stores past conversation summaries and facts as embeddings.
    Allows semantic search to find relevant past experiences.
    """

    def __init__(self, config: AgentConfig = DEFAULT_CONFIG):
        self._config = config
        self._collection = None
        self._client = None

    def _ensure_initialized(self):
        if self._collection is not None:
            return

        try:
            import chromadb

            self._client = chromadb.PersistentClient(
                path=self._config.chroma_persist_dir
            )
            self._collection = self._client.get_or_create_collection(
                name=self._config.long_term_memory_collection,
                metadata={"hnsw:space": "cosine"},
            )
        except ImportError:
            raise ImportError(
                "ChromaDB is required for long-term memory. "
                "Install it with: pip install chromadb"
            )

    def store(self, content: str, metadata: dict | None = None):
        self._ensure_initialized()
        entry_id = hashlib.md5(content.encode()).hexdigest()[:16]
        meta = metadata or {}
        meta = {k: str(v) for k, v in meta.items()}

        existing = self._collection.get(ids=[entry_id])
        if existing and existing["ids"]:
            return

        self._collection.add(
            documents=[content],
            metadatas=[meta],
            ids=[entry_id],
        )

    def search(self, query: str, n_results: int = 3) -> list[MemoryEntry]:
        self._ensure_initialized()

        count = self._collection.count()
        if count == 0:
            return []

        n = min(n_results, count)
        results = self._collection.query(query_texts=[query], n_results=n)

        entries = []
        for i in range(len(results["ids"][0])):
            entries.append(
                MemoryEntry(
                    content=results["documents"][0][i],
                    metadata=results["metadatas"][0][i] if results["metadatas"] else {},
                    entry_id=results["ids"][0][i],
                )
            )
        return entries

    @property
    def count(self) -> int:
        self._ensure_initialized()
        return self._collection.count()


class EpisodicMemory:
    """File-based episodic memory — stores summaries of completed tasks.

    Each completed task is saved as a JSON entry. This gives the agent
    a sense of "I've done something like this before."
    """

    def __init__(self, storage_path: str | None = None):
        self._path = Path(storage_path or "episodic_memory.json")
        self._episodes: list[dict] = []
        self._load()

    def _load(self):
        if self._path.exists():
            try:
                self._episodes = json.loads(self._path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, IOError):
                self._episodes = []

    def _save(self):
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps(self._episodes, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_episode(self, query: str, answer: str, steps: int, reflection: str = ""):
        episode = {
            "query": query,
            "answer": answer[:500],
            "steps": steps,
            "reflection": reflection,
        }
        self._episodes.append(episode)
        self._save()

    def get_recent(self, n: int = 5) -> list[dict]:
        return self._episodes[-n:]

    @property
    def count(self) -> int:
        return len(self._episodes)
