import hashlib
from dataclasses import dataclass, field


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        raw = self.metadata.get("source", "") + self.text
        return hashlib.md5(raw.encode("utf-8")).hexdigest()
