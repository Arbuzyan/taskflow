
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task, TaskPriority, TaskStatus


def get_tasks_by_project(
    db: Session,
    project_id: int,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
) -> list[Task]:
    statement = select(Task).where(
        Task.project_id == project_id
    )

    if status is not None:
        statement = statement.where(Task.status == status)

    if priority is not None:
        statement = statement.where(Task.priority == priority)

    statement = statement.order_by(Task.created_at.desc())

    return list(db.scalars(statement).all())



def get_task_by_id(
    db: Session,
    task_id: int,
    project_id: int,
) -> Task | None:
    statement = select(Task).where(
        Task.id == task_id,
        Task.project_id == project_id,
    )

    return db.scalar(statement)


def create_task(
    db: Session,
    project_id: int,
    title: str,
    description: str | None,
    priority,
    due_date,
) -> Task:
    task = Task(
        project_id=project_id,
        title=title,
        description=description,
        priority=priority,
        due_date=due_date,
    )

    db.add(task)
    db.flush()

    return task


def update_task(
    db: Session,
    task: Task,
    update_data: dict,
) -> Task:
    for field, value in update_data.items():
        setattr(task, field, value)

    db.flush()

    return task


def delete_task(
    db: Session,
    task: Task,
) -> None:
    db.delete(task)
    db.flush()
