from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
import uuid


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class JobRecord:
    id: str
    label: str
    status: JobStatus = JobStatus.QUEUED
    progress: float = 0.0
    error: str | None = None
    output: str | None = None
    meta: dict = field(default_factory=dict)


class JobManager:
    """Keeps a small history of jobs for the UI."""

    def __init__(self, max_history: int = 100) -> None:
        self._jobs: list[JobRecord] = []
        self._max = max_history

    def new(self, label: str, meta: dict | None = None) -> JobRecord:
        rec = JobRecord(id=str(uuid.uuid4())[:8], label=label, meta=meta or {})
        self._jobs.append(rec)
        if len(self._jobs) > self._max:
            self._jobs = self._jobs[-self._max:]
        return rec

    def all(self) -> list[JobRecord]:
        return list(self._jobs)

    def clear_finished(self) -> None:
        self._jobs = [j for j in self._jobs if j.status in (JobStatus.QUEUED, JobStatus.RUNNING)]
