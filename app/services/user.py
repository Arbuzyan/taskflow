
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import User
from app.repositories.user import (
    create_user,
    get_user_by_email,
    get_user_by_username,
)
from app.schemas.user import UserCreate


def register_user(db: Session, user_data: UserCreate) -> User:
    if get_user_by_email(db, str(user_data.email)):
        raise ValueError("Email is already registered")

    if get_user_by_username(db, user_data.username):
        raise ValueError("Username is already taken")

    hashed_password = hash_password(user_data.password)

    user = create_user(
        db=db,
        email=str(user_data.email),
        username=user_data.username,
        hashed_password=hashed_password,
    )

    db.commit()
    db.refresh(user)

    return user
