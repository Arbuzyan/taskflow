
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_project():
    unique_id = uuid4().hex
    email = f"project_{unique_id}@example.com"
    username = f"project_{unique_id}"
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
    headers = {"Authorization": f"Bearer {token}"}

    # Создаём проект
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Pytest Project",
            "description": "Project created during automated testing",
        },
    )

    assert project_response.status_code == 201

    data = project_response.json()

    assert data["name"] == "Pytest Project"
    assert data["description"] == "Project created during automated testing"
    assert "id" in data



def test_list_projects():
    unique_id = uuid4().hex
    email = f"list_{unique_id}@example.com"
    username = f"list_{unique_id}"
    password = "TestPassword123!"

    # Регистрируем пользователя
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
        },
    )

    # Авторизуемся
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создаём проект
    client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "List Test Project",
            "description": "Testing project list",
        },
    )

    # Получаем список проектов
    response = client.get(
        "/api/v1/projects",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["name"] == "List Test Project"



def test_get_project():
    unique_id = uuid4().hex
    email = f"get_{unique_id}@example.com"
    username = f"get_{unique_id}"
    password = "TestPassword123!"

    # Регистрируем пользователя
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
        },
    )

    # Авторизуемся
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создаём проект
    create_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Get Test Project",
            "description": "Testing single project retrieval",
        },
    )

    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    # Получаем проект по ID
    response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == project_id
    assert response.json()["name"] == "Get Test Project"



def test_update_project():
    unique_id = uuid4().hex
    email = f"update_{unique_id}@example.com"
    username = f"update_{unique_id}"
    password = "TestPassword123!"

    # Регистрируем пользователя
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
        },
    )

    # Авторизуемся
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создаём проект
    create_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Original Project",
            "description": "Original description",
        },
    )

    assert create_response.status_code == 201
    project_id = create_response.json()["id"]

    # Обновляем название
    response = client.patch(
        f"/api/v1/projects/{project_id}",
        headers=headers,
        json={"name": "Updated Project"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Project"
    assert response.json()["description"] == "Original description"



def test_delete_project():
    unique_id = uuid4().hex
    email = f"delete_{unique_id}@example.com"
    username = f"delete_{unique_id}"
    password = "TestPassword123!"

    # Регистрируем пользователя
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
        },
    )

    # Авторизуемся
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создаём проект
    create_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Project To Delete",
            "description": "This project will be deleted",
        },
    )

    assert create_response.status_code == 201
    project_id = create_response.json()["id"]

    # Удаляем проект
    delete_response = client.delete(
        f"/api/v1/projects/{project_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    # Проверяем, что проект больше недоступен
    get_response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_user_cannot_access_foreign_project():
    unique_id = uuid4().hex
    password = "TestPassword123!"

    # Создаём двух пользователей
    users = []

    for role in ("owner", "attacker"):
        email = f"{role}_{unique_id}@example.com"
        username = f"{role}_{unique_id}"

        client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
            },
        )

        login_response = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
        )

        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    # Владелец создаёт проект
    create_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Private Project",
            "description": "Owner only",
        },
    )

    assert create_response.status_code == 201
    project_id = create_response.json()["id"]

    # Второй пользователь пытается получить чужой проект
    response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=attacker_headers,
    )

    assert response.status_code == 404



def test_user_cannot_see_foreign_projects():
    unique_id = uuid4().hex
    password = "TestPassword123!"

    users = []

    for role in ("owner", "attacker"):
        email = f"{role}_{unique_id}@example.com"
        username = f"{role}_{unique_id}"

        client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
            },
        )

        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    # Владелец создаёт приватный проект
    create_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Owner Private Project",
            "description": "Not visible to other users",
        },
    )

    assert create_response.status_code == 201

    # Второй пользователь получает свой список
    response = client.get(
        "/api/v1/projects",
        headers=attacker_headers,
    )

    assert response.status_code == 200
    assert response.json() == []



def test_user_cannot_update_foreign_project():
    unique_id = uuid4().hex
    password = "TestPassword123!"

    users = []

    for role in ("owner", "attacker"):
        email = f"{role}_{unique_id}@example.com"
        username = f"{role}_{unique_id}"

        client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
            },
        )

        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    # Владелец создаёт проект
    create_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Protected Project",
            "description": "Original description",
        },
    )

    assert create_response.status_code == 201
    project_id = create_response.json()["id"]

    # Второй пользователь пытается изменить проект
    response = client.patch(
        f"/api/v1/projects/{project_id}",
        headers=attacker_headers,
        json={"name": "Hacked Project"},
    )

    assert response.status_code == 404

    # Проверяем, что проект владельца не изменился
    owner_response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=owner_headers,
    )

    assert owner_response.status_code == 200
    assert owner_response.json()["name"] == "Protected Project"



def test_user_cannot_delete_foreign_project():
    unique_id = uuid4().hex
    password = "TestPassword123!"

    users = []

    for role in ("owner", "attacker"):
        email = f"{role}_{unique_id}@example.com"
        username = f"{role}_{unique_id}"

        client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
            },
        )

        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    # Владелец создаёт проект
    create_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Protected Project",
            "description": "Must not be deleted by another user",
        },
    )

    assert create_response.status_code == 201
    project_id = create_response.json()["id"]

    # Второй пользователь пытается удалить проект
    response = client.delete(
        f"/api/v1/projects/{project_id}",
        headers=attacker_headers,
    )

    assert response.status_code == 404

    # Проверяем, что проект всё ещё существует
    owner_response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=owner_headers,
    )

    assert owner_response.status_code == 200
    assert owner_response.json()["name"] == "Protected Project"
