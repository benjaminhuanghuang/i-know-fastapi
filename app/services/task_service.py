import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.project import Project
from app.models.task import Task
from app.models.workspace import WorkspaceRole
from app.repositories.task_repository import TaskRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.task import TaskCreate, TaskUpdate

_WRITE_ROLES = {WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.MEMBER}


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._tasks = TaskRepository(session)
        self._workspaces = WorkspaceRepository(session)

    async def _require_membership(self, *, workspace_id: uuid.UUID, user_id: uuid.UUID) -> None:
        membership = await self._workspaces.get_membership(
            workspace_id=workspace_id, user_id=user_id
        )
        if membership is None or membership.role not in _WRITE_ROLES:
            raise PermissionDeniedError("You do not have access to this workspace")

    async def create_task(
        self, *, project: Project, user_id: uuid.UUID, data: TaskCreate
    ) -> Task:
        await self._require_membership(workspace_id=project.workspace_id, user_id=user_id)
        task = await self._tasks.create(
            project_id=project.id, title=data.title, assignee_id=data.assignee_id
        )
        await self._session.commit()
        return task

    async def get_task_or_404(
        self, *, task_id: uuid.UUID, workspace_id: uuid.UUID, user_id: uuid.UUID
    ) -> Task:
        await self._require_membership(workspace_id=workspace_id, user_id=user_id)
        task = await self._tasks.get(task_id)
        if task is None:
            raise NotFoundError("Task not found")
        return task

    async def update_task(self, *, task: Task, data: TaskUpdate) -> Task:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(task, field, value)
        await self._session.commit()
        return task

    async def list_tasks(
        self, *, project: Project, user_id: uuid.UUID, limit: int, cursor: str | None
    ) -> tuple[list[Task], str | None]:
        await self._require_membership(workspace_id=project.workspace_id, user_id=user_id)
        return await self._tasks.list_by_project(
            project_id=project.id, limit=limit, cursor=cursor
        )
