import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Optional


@dataclass
class ContactProfile:
    name: str
    email: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    notes: str = ""
    last_contacted: Optional[str] = None
    tags: Optional[list[str]] = None


class ContactMemory:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.contacts: Dict[str, ContactProfile] = {}

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._save()
        else:
            self.load()

    def load(self):
        with open(self.path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.contacts = {
            key: ContactProfile(**value) for key, value in raw.items()
        }

    def _save(self):
        data = {key: asdict(value) for key, value in self.contacts.items()}
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def add_contact(self, alias: str, profile: ContactProfile):
        self.contacts[alias] = profile
        self._save()

    def get_contact(self, alias: str) -> Optional[ContactProfile]:
        return self.contacts.get(alias)
