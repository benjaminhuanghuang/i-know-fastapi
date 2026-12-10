import base64
import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task


@dataclass
class Cursor:
    created_at: datetime
    id: uuid.UUID

    def encode(self) -> str:
        raw = f"{self.created_at.isoformat()}|{self.id}"
        return base64.urlsafe_b64encode(raw.encode()).decode()

    @classmethod
    def decode(cls, value: str) -> "Cursor":
        raw = base64.urlsafe_b64decode(value.encode()).decode()
        created_at_raw, id_raw = raw.split("|")
        return cls(created_at=datetime.fromisoformat(created_at_raw), id=uuid.UUID(id_raw))


class TaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, task_id: uuid.UUID) -> Task | None:
        return await self._session.get(Task, task_id)

    async def create(
        self, *, project_id: uuid.UUID, title: str, assignee_id: uuid.UUID | None
    ) -> Task:
        task = Task(project_id=project_id, title=title, assignee_id=assignee_id)
        self._session.add(task)
        await self._session.flush()
        return task

    async def list_by_project(
        self, *, project_id: uuid.UUID, limit: int, cursor: str | None
    ) -> tuple[list[Task], str | None]:
        query = select(Task).where(Task.project_id == project_id)

        if cursor is not None:
            decoded = Cursor.decode(cursor)
            query = query.where(
                tuple_(Task.created_at, Task.id) < (decoded.created_at, decoded.id)
            )

        query = query.order_by(Task.created_at.desc(), Task.id.desc()).limit(limit + 1)
        result = await self._session.execute(query)
        tasks = list(result.scalars().all())

        next_cursor = None
        if len(tasks) > limit:
            tasks = tasks[:limit]
            last = tasks[-1]
            next_cursor = Cursor(created_at=last.created_at, id=last.id).encode()

        return tasks, next_cursor
