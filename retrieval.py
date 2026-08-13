import json
from pathlib import Path
from typing import Dict, List, Tuple


class SimpleDocumentIndex:
    def __init__(self, index_path: Path):
        self.index_path = Path(index_path)
        self.documents: List[Dict] = []
        self.load()

    def load(self):
        if self.index_path.exists():
            try:
                with open(self.index_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.documents = data.get("documents", [])
            except Exception:
                self.documents = []
        else:
            self.documents = []

    def save(self):
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump({"documents": self.documents}, f, indent=2)

    def add_documents(self, extracted: Dict[str, Dict]):
        for relative_path, meta in extracted.items():
            text = (meta.get("text") or "").strip()
            if not text:
                continue
            doc = {
                "id": relative_path,
                "path": meta.get("path"),
                "relative_path": relative_path,
                "extension": meta.get("extension"),
                "text": text,
            }
            # dedupe by relative path
            if not any(d["id"] == relative_path for d in self.documents):
                self.documents.append(doc)
        self.save()

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        q = query.lower()
        q_tokens = {token for token in q.replace("/", " ").replace("-", " ").split() if token}
        if not q_tokens:
            return []

        scored: List[Tuple[float, Dict]] = []
        for doc in self.documents:
            text = (doc.get("text") or "").lower()
            tokens = set(text.replace("/", " ").replace("-", " ").split())
            overlap = len(q_tokens & tokens)
            if overlap == 0:
                continue
            score = overlap + (sum(1 for q in q_tokens if q in text) * 0.2)
            scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = [doc for _, doc in scored[:top_k]]
        return results
