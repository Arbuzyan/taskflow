from uuid import uuid4
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_register_user():
    unique_id = uuid4().hex

    email = f"pytest_{unique_id}@example.com"
    username = f"pytest_{unique_id}"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == email
    assert data["username"] == username
    assert "hashed_password" not in data


def test_register_duplicate_email():
    username = f"duplicate_{uuid4().hex}"
    email = f"duplicate_{uuid4().hex}@example.com"

    user_data = {
        "email": email,
        "username": username,
        "password": "TestPassword123!",
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"]



def test_register_invalid_email():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "not-an-email",
            "username": "invalid_user",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 422



def test_login_success():
    unique_id = uuid4().hex
    email = f"login_{unique_id}@example.com"
    password = "TestPassword123!"

    # Сначала регистрируем пользователя
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": f"login_{unique_id}",
            "password": password,
        },
    )

    assert register_response.status_code == 201

    # Затем выполняем вход
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    data = login_response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"



def test_login_wrong_password():
    unique_id = uuid4().hex
    email = f"wrong_password_{unique_id}@example.com"

    # Создаём пользователя
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": f"wrong_password_{unique_id}",
            "password": "CorrectPassword123!",
        },
    )

    assert register_response.status_code == 201

    # Пытаемся войти с неправильным паролем
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "WrongPassword123!",
        },
    )

    assert login_response.status_code == 401
    assert login_response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in login_response.json()



def test_login_nonexistent_user():
    email = f"missing_{uuid4().hex}@example.com"

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"



def test_get_current_user():
    unique_id = uuid4().hex
    email = f"current_{unique_id}@example.com"
    username = f"current_{unique_id}"
    password = "TestPassword123!"

    # Регистрируем пользователя
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
        },
    )

    assert register_response.status_code == 201

    # Получаем JWT
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Запрашиваем профиль с JWT
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == email
    assert data["username"] == username
    assert "hashed_password" not in data



def test_get_current_user_without_token():
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401
