import uuid

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUserId, SessionDep
from app.core.exceptions import NotFoundError
from app.models.project import Project
from app.schemas.task import CursorPage, TaskCreate, TaskRead, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/projects/{project_id}/tasks", tags=["tasks"])


async def _get_project(session: SessionDep, project_id: uuid.UUID) -> Project:
    project = await session.get(Project, project_id)
    if project is None:
        raise NotFoundError("Project not found")
    return project


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: uuid.UUID,
    data: TaskCreate,
    session: SessionDep,
    user_id: CurrentUserId,
) -> TaskRead:
    project = await _get_project(session, project_id)
    task = await TaskService(session).create_task(project=project, user_id=user_id, data=data)
    return TaskRead.model_validate(task)


@router.get("", response_model=CursorPage)
async def list_tasks(
    project_id: uuid.UUID,
    session: SessionDep,
    user_id: CurrentUserId,
    cursor: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
) -> CursorPage:
    project = await _get_project(session, project_id)
    tasks, next_cursor = await TaskService(session).list_tasks(
        project=project, user_id=user_id, limit=limit, cursor=cursor
    )
    return CursorPage(
        items=[TaskRead.model_validate(task) for task in tasks], next_cursor=next_cursor
    )


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    project_id: uuid.UUID,
    task_id: uuid.UUID,
    data: TaskUpdate,
    session: SessionDep,
    user_id: CurrentUserId,
) -> TaskRead:
    project = await _get_project(session, project_id)
    service = TaskService(session)
    task = await service.get_task_or_404(
        task_id=task_id, workspace_id=project.workspace_id, user_id=user_id
    )
    task = await service.update_task(task=task, data=data)
    return TaskRead.model_validate(task)
