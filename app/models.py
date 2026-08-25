from dataclasses import dataclass, field
from typing import Any


@dataclass
class DocumentChunk:
    text: str
    filename: str
    heading: str
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def source(self) -> str:
        return f"{self.filename} — {self.heading}"