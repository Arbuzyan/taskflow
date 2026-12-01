
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url
from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import User, Project, Task


if not settings.TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not configured")

test_db_name = make_url(settings.TEST_DATABASE_URL).database

if test_db_name != "taskflow_test":
    raise RuntimeError(
        f"Unsafe test database: {test_db_name}. "
        "Expected: taskflow_test"
    )

test_engine = create_engine(
    settings.TEST_DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture(autouse=True)
def isolate_database():
    # Подготавливаем чистую тестовую базу
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    # Подменяем подключение приложения на тестовую БД
    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    yield

    # Убираем переопределение после теста
    app.dependency_overrides.pop(get_db, None)

    # Удаляем тестовые таблицы и данные
    Base.metadata.drop_all(bind=test_engine)
