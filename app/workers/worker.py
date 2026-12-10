from typing import Any

from arq import cron
from arq.connections import RedisSettings

from app.core.config import get_settings

settings = get_settings()


async def send_task_assigned_notification(
    ctx: dict[str, Any], *, task_id: str, assignee_id: str
) -> None:
    """Placeholder for a notification side-effect (email/push/webhook)."""
    print(f"notify: task {task_id} assigned to {assignee_id}")


async def cleanup_stale_sessions(ctx: dict[str, Any]) -> None:
    """Placeholder for a periodic housekeeping job."""
    print("cleanup: stale sessions")


class WorkerSettings:
    functions = [send_task_assigned_notification]
    cron_jobs = [cron(cleanup_stale_sessions, hour=3, minute=0)]
    redis_settings = RedisSettings.from_dsn(str(settings.redis_url))
