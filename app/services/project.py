
from sqlalchemy.orm import Session

from app.models import Project
from app.repositories.project import (
    create_project,
    delete_project,
    get_project_by_id,
    get_projects_by_user,
    update_project,
)
from app.schemas.project import ProjectCreate, ProjectUpdate


def create_user_project(
    db: Session,
    user_id: int,
    project_data: ProjectCreate,
) -> Project:
    project = create_project(
        db=db,
        user_id=user_id,
        name=project_data.name,
        description=project_data.description,
    )

    db.commit()
    db.refresh(project)

    return project


def list_user_projects(db: Session, user_id: int) -> list[Project]:
    return get_projects_by_user(db, user_id)


def get_user_project(
    db: Session,
    project_id: int,
    user_id: int,
) -> Project:
    project = get_project_by_id(db, project_id, user_id)

    if project is None:
        raise LookupError("Project not found")

    return project


def edit_user_project(
    db: Session,
    project_id: int,
    user_id: int,
    update_data: ProjectUpdate,
) -> Project:
    project = get_user_project(db, project_id, user_id)

    changes = update_data.model_dump(exclude_unset=True)

    if not changes:
        raise ValueError("At least one field must be provided")

    update_project(db, project, changes)

    db.commit()
    db.refresh(project)

    return project


def remove_user_project(
    db: Session,
    project_id: int,
    user_id: int,
) -> None:
    project = get_user_project(db, project_id, user_id)

    delete_project(db, project)
    db.commit()
