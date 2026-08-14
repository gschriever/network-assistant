import json
from pathlib import Path
from typing import List


class StyleCorpus:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._save({"examples": []})
        self._load()

    def _load(self):
        with open(self.path, "r", encoding="utf-8") as f:
            self._data = json.load(f)

    def _save(self, data=None):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data or self._data, f, indent=2)

    def add_example(self, name: str, text: str):
        ex = {"name": name, "text": text}
        self._data.setdefault("examples", []).append(ex)
        self._save()

    def list_examples(self) -> List[dict]:
        return self._data.get("examples", [])

    def build_style_snippet(self, max_examples: int = 5) -> str:
        examples = self.list_examples()[:max_examples]
        parts = [f"Example: {e['name']}\n{e['text']}" for e in examples]
        return "\n\n".join(parts)
