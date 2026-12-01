from sqlalchemy.orm import Session

from app.core.security import (
    verify_password,
    create_access_token,
)
from app.repositories.user import get_user_by_email
from app.schemas.user import UserLogin


def authenticate_user(db: Session, credentials: UserLogin) -> str | None:
    user = get_user_by_email(db, str(credentials.email))

    if not user:
        return None

    if not verify_password(credentials.password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return create_access_token(user.id)