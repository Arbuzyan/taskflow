
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User, TaskPriority, TaskStatus as TaskStatusEnum
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate

from app.services.task import (
    create_project_task,
    list_project_tasks,
    get_project_task,
    edit_project_task,
    remove_project_task,
)


router = APIRouter(
    prefix="/projects/{project_id}/tasks",
    tags=["Tasks"],
)


@router.post(
    "",
    response_model=TaskRead,
    status_code=http_status.HTTP_201_CREATED,
)
def create_task_endpoint(
    project_id: int,
    task_data: TaskCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    try:
        return create_project_task(
            db,
            project_id,
            current_user.id,
            task_data,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.get("", response_model=list[TaskRead])
def list_tasks_endpoint(
    project_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    status: TaskStatusEnum | None = None,
    priority: TaskPriority | None = None,
):
    try:
        return list_project_tasks(
            db,
            project_id,
            current_user.id,
            status,
            priority,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error



@router.get("/{task_id}", response_model=TaskRead)
def get_task_endpoint(
    project_id: int,
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    try:
        return get_project_task(
            db,
            task_id,
            project_id,
            current_user.id,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.patch("/{task_id}", response_model=TaskRead)
def update_task_endpoint(
    project_id: int,
    task_id: int,
    task_data: TaskUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    try:
        return edit_project_task(
            db,
            task_id,
            project_id,
            current_user.id,
            task_data,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=http_status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(error),
        ) from error


@router.delete(
    "/{task_id}",
    status_code=http_status.HTTP_204_NO_CONTENT,
)
def delete_task_endpoint(
    project_id: int,
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    try:
        remove_project_task(
            db,
            task_id,
            project_id,
            current_user.id,
        )
    except LookupError as error:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return Response(status_code=http_status.HTTP_204_NO_CONTENT)
