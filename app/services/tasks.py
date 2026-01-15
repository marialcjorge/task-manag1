from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from threading import Lock

from app.schemas.task import Task, TaskCreate, TaskUpdate


@dataclass
class _TaskRecord:
    id: int
    title: str
    description: str | None
    completed: bool
    created_at: datetime
    updated_at: datetime


class TaskService:
    def __init__(self) -> None:
        self._lock = Lock()
        self._tasks: dict[int, _TaskRecord] = {}
        self._next_id = 1

    def reset(self) -> None:
        with self._lock:
            self._tasks = {}
            self._next_id = 1

    def create(self, payload: TaskCreate) -> Task:
        now = datetime.now(timezone.utc)
        with self._lock:
            task_id = self._next_id
            self._next_id += 1
            rec = _TaskRecord(
                id=task_id,
                title=payload.title,
                description=payload.description,
                completed=payload.completed,
                created_at=now,
                updated_at=now,
            )
            self._tasks[task_id] = rec
        return self._to_schema(rec)

    def list(self) -> list[Task]:
        with self._lock:
            recs = list(self._tasks.values())
        return [self._to_schema(r) for r in recs]

    def get(self, task_id: int) -> Task | None:
        with self._lock:
            rec = self._tasks.get(task_id)
        return self._to_schema(rec) if rec else None

    def update(self, task_id: int, payload: TaskUpdate) -> Task | None:
        with self._lock:
            rec = self._tasks.get(task_id)
            if rec is None:
                return None
            if payload.title is not None:
                rec.title = payload.title
            if payload.description is not None:
                rec.description = payload.description
            if payload.completed is not None:
                rec.completed = payload.completed
            rec.updated_at = datetime.now(timezone.utc)
            self._tasks[task_id] = rec
        return self._to_schema(rec)

    def delete(self, task_id: int) -> bool:
        with self._lock:
            if task_id not in self._tasks:
                return False
            del self._tasks[task_id]
        return True

    @staticmethod
    def _to_schema(rec: _TaskRecord) -> Task:
        return Task(
            id=rec.id,
            title=rec.title,
            description=rec.description,
            completed=rec.completed,
            created_at=rec.created_at,
            updated_at=rec.updated_at,
        )


task_service = TaskService()
