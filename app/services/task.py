
from sqlalchemy.orm import Session

from app.models import Task, TaskPriority, TaskStatus
from app.repositories.project import get_project_by_id
from app.repositories.task import (
    create_task,
    delete_task,
    get_task_by_id,
    get_tasks_by_project,
    update_task,
)
from app.schemas.task import TaskCreate, TaskUpdate


def create_project_task(
    db: Session,
    project_id: int,
    user_id: int,
    task_data: TaskCreate,
) -> Task:
    project = get_project_by_id(db, project_id, user_id)

    if project is None:
        raise LookupError("Project not found")

    task = create_task(
        db=db,
        project_id=project_id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        due_date=task_data.due_date,
    )

    db.commit()
    db.refresh(task)

    return task



def list_project_tasks(
    db: Session,
    project_id: int,
    user_id: int,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
) -> list[Task]:
    project = get_project_by_id(db, project_id, user_id)

    if project is None:
        raise LookupError("Project not found")

    return get_tasks_by_project(
        db,
        project_id,
        status,
        priority,
    )



def get_project_task(
    db: Session,
    task_id: int,
    project_id: int,
    user_id: int,
) -> Task:
    project = get_project_by_id(db, project_id, user_id)

    if project is None:
        raise LookupError("Project not found")

    task = get_task_by_id(db, task_id, project_id)

    if task is None:
        raise LookupError("Task not found")

    return task


def edit_project_task(
    db: Session,
    task_id: int,
    project_id: int,
    user_id: int,
    update_data: TaskUpdate,
) -> Task:
    task = get_project_task(
        db,
        task_id,
        project_id,
        user_id,
    )

    changes = update_data.model_dump(exclude_unset=True)

    if not changes:
        raise ValueError("At least one field must be provided")

    if "title" in changes and changes["title"] is None:
        raise ValueError("Task title cannot be null")

    update_task(db, task, changes)

    db.commit()
    db.refresh(task)

    return task


def remove_project_task(
    db: Session,
    task_id: int,
    project_id: int,
    user_id: int,
) -> None:
    task = get_project_task(
        db,
        task_id,
        project_id,
        user_id,
    )

    delete_task(db, task)
    db.commit()
