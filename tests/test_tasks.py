
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_task():
    unique_id = uuid4().hex
    email = f"task_{unique_id}@example.com"
    username = f"task_{unique_id}"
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

    # Авторизуемся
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
            "name": "Task Test Project",
            "description": "Project for task testing",
        },
    )

    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    # Создаём задачу
    task_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        json={
            "title": "Test Task",
            "description": "Testing task creation",
            "priority": "high",
        },
    )

    assert task_response.status_code == 201

    data = task_response.json()

    assert data["title"] == "Test Task"
    assert data["description"] == "Testing task creation"
    assert data["status"] == "todo"
    assert data["priority"] == "high"
    assert data["project_id"] == project_id



def test_list_tasks():
    unique_id = uuid4().hex
    email = f"list_tasks_{unique_id}@example.com"
    username = f"list_tasks_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Task List Project",
            "description": "Testing task list",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём две задачи
    for title in ("First Task", "Second Task"):
        response = client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=headers,
            json={"title": title},
        )
        assert response.status_code == 201

    # Получаем список задач
    response = client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 2
    assert {task["title"] for task in data} == {
        "First Task",
        "Second Task",
    }



def test_get_task():
    unique_id = uuid4().hex
    email = f"get_task_{unique_id}@example.com"
    username = f"get_task_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Task Get Project",
            "description": "Testing single task retrieval",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём задачу
    create_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        json={
            "title": "Task To Retrieve",
            "description": "Testing task retrieval by ID",
        },
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Получаем задачу по ID
    response = client.get(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Task To Retrieve"
    assert response.json()["project_id"] == project_id



def test_update_task():
    unique_id = uuid4().hex
    email = f"update_task_{unique_id}@example.com"
    username = f"update_task_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Task Update Project",
            "description": "Testing task update",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём задачу
    create_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        json={
            "title": "Original Task",
            "description": "Original description",
            "priority": "medium",
        },
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Обновляем задачу
    response = client.patch(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=headers,
        json={
            "title": "Updated Task",
            "status": "in_progress",
            "priority": "high",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Updated Task"
    assert data["status"] == "in_progress"
    assert data["priority"] == "high"
    assert data["description"] == "Original description"



def test_delete_task():
    unique_id = uuid4().hex
    email = f"delete_task_{unique_id}@example.com"
    username = f"delete_task_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Task Delete Project",
            "description": "Testing task deletion",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём задачу
    create_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        json={"title": "Task To Delete"},
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Удаляем задачу
    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    # Проверяем, что задача больше недоступна
    get_response = client.get(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=headers,
    )

    assert get_response.status_code == 404



def test_filter_tasks_by_status():
    unique_id = uuid4().hex
    email = f"filter_{unique_id}@example.com"
    username = f"filter_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Filter Test Project",
            "description": "Testing status filtering",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём две задачи
    first_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        json={"title": "Todo Task"},
    )

    second_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        json={"title": "In Progress Task"},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    second_task_id = second_response.json()["id"]

    # Переводим вторую задачу в in_progress
    update_response = client.patch(
        f"/api/v1/projects/{project_id}/tasks/{second_task_id}",
        headers=headers,
        json={"status": "in_progress"},
    )

    assert update_response.status_code == 200

    # Фильтруем задачи по статусу todo
    response = client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        params={"status": "todo"},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Todo Task"
    assert data[0]["status"] == "todo"



def test_filter_tasks_by_priority():
    unique_id = uuid4().hex
    email = f"priority_{unique_id}@example.com"
    username = f"priority_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Priority Filter Project",
            "description": "Testing priority filtering",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём задачи с разными приоритетами
    for title, priority in (
        ("Low Task", "low"),
        ("High Task", "high"),
        ("Medium Task", "medium"),
    ):
        response = client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=headers,
            json={
                "title": title,
                "priority": priority,
            },
        )

        assert response.status_code == 201

    # Фильтруем задачи по приоритету high
    response = client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        params={"priority": "high"},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "High Task"
    assert data[0]["priority"] == "high"



def test_filter_tasks_by_status_and_priority():
    unique_id = uuid4().hex
    email = f"combined_{unique_id}@example.com"
    username = f"combined_{unique_id}"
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
    project_response = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Combined Filter Project",
            "description": "Testing combined filters",
        },
    )

    project_id = project_response.json()["id"]

    # Создаём три задачи с разными комбинациями
    tasks = [
        ("Target Task", "in_progress", "high"),
        ("Wrong Status", "todo", "high"),
        ("Wrong Priority", "in_progress", "low"),
    ]

    for title, status, priority in tasks:
        response = client.post(
            f"/api/v1/projects/{project_id}/tasks",
            headers=headers,
            json={
                "title": title,
                "priority": priority,
            },
        )

        assert response.status_code == 201

        task_id = response.json()["id"]

        # Устанавливаем нужный статус
        update_response = client.patch(
            f"/api/v1/projects/{project_id}/tasks/{task_id}",
            headers=headers,
            json={"status": status},
        )

        assert update_response.status_code == 200

    # Применяем оба фильтра
    response = client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=headers,
        params={
            "status": "in_progress",
            "priority": "high",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Target Task"
    assert data[0]["status"] == "in_progress"
    assert data[0]["priority"] == "high"



def test_user_cannot_access_foreign_task():
    unique_id = uuid4().hex
    password = "TestPassword123!"

    users = []

    # Создаём владельца и второго пользователя
    for role in ("owner", "attacker"):
        email = f"{role}_{unique_id}@example.com"
        username = f"{role}_{unique_id}"

        register_response = client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
            },
        )

        assert register_response.status_code == 201

        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        assert login_response.status_code == 200

        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    # Владелец создаёт проект
    project_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Private Task Project",
            "description": "Owner only",
        },
    )

    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    # Владелец создаёт задачу
    task_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=owner_headers,
        json={"title": "Private Task"},
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    # Второй пользователь пытается получить задачу
    response = client.get(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=attacker_headers,
    )

    assert response.status_code == 404



def test_user_cannot_see_foreign_tasks():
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

        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    project_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Private Project",
            "description": "Owner only",
        },
    )

    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=owner_headers,
        json={"title": "Private Task"},
    )

    response = client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=attacker_headers,
    )

    assert response.status_code == 404



def test_user_cannot_update_foreign_task():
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

        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    project_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Private Project",
            "description": "Owner only",
        },
    )

    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    task_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=owner_headers,
        json={"title": "Original Task"},
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    response = client.patch(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=attacker_headers,
        json={"title": "Hacked Task"},
    )

    assert response.status_code == 404

    # Проверяем, что исходная задача не изменилась
    owner_check = client.get(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=owner_headers,
    )

    assert owner_check.status_code == 200
    assert owner_check.json()["title"] == "Original Task"



def test_user_cannot_delete_foreign_task():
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

        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    project_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Private Project",
            "description": "Owner only",
        },
    )

    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    task_response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=owner_headers,
        json={"title": "Original Task"},
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    response = client.delete(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=attacker_headers,
    )

    assert response.status_code == 404

    # Проверяем, что задача всё ещё существует
    owner_check = client.get(
        f"/api/v1/projects/{project_id}/tasks/{task_id}",
        headers=owner_headers,
    )

    assert owner_check.status_code == 200
    assert owner_check.json()["title"] == "Original Task"



def test_user_cannot_create_task_in_foreign_project():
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

        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        users.append({"Authorization": f"Bearer {token}"})

    owner_headers, attacker_headers = users

    project_response = client.post(
        "/api/v1/projects",
        headers=owner_headers,
        json={
            "name": "Private Project",
            "description": "Owner only",
        },
    )

    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    response = client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=attacker_headers,
        json={"title": "Unauthorized Task"},
    )

    assert response.status_code == 404

    # Проверяем, что задача не появилась у владельца
    owner_check = client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=owner_headers,
    )

    assert owner_check.status_code == 200
    assert owner_check.json() == []
