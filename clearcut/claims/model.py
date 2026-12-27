from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Claim:
    id: str
    title: str
    start: float
    end: float
    claimant: str = ""
    claim_type: str = "audio"          # "audio" | "video" | "audio+video"
    source_platform: str = "youtube"
    recorded_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    notes: str = ""

    def duration(self) -> float:
        return max(0.0, self.end - self.start)

    def __post_init__(self) -> None:
        if self.start < 0 or self.end < 0:
            raise ValueError("Claim times must be non-negative.")
        if self.end < self.start:
            raise ValueError(f"Claim end ({self.end}) precedes start ({self.start}).")
