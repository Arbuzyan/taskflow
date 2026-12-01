
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project


def get_projects_by_user(db: Session, user_id: int) -> list[Project]:
    statement = (
        select(Project)
        .where(Project.user_id == user_id)
        .order_by(Project.created_at.desc())
    )
    return list(db.scalars(statement).all())


def get_project_by_id(
    db: Session,
    project_id: int,
    user_id: int,
) -> Project | None:
    statement = select(Project).where(
        Project.id == project_id,
        Project.user_id == user_id,
    )
    return db.scalar(statement)


def create_project(
    db: Session,
    user_id: int,
    name: str,
    description: str | None,
) -> Project:
    project = Project(
        user_id=user_id,
        name=name,
        description=description,
    )

    db.add(project)
    db.flush()

    return project


def update_project(
    db: Session,
    project: Project,
    update_data: dict,
) -> Project:
    for field, value in update_data.items():
        setattr(project, field, value)

    db.flush()
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
    db.flush()
