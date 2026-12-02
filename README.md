# TaskFlow API

[![TaskFlow Tests](https://github.com/Arbuzyan/taskflow/actions/workflows/tests.yml/badge.svg)](https://github.com/Arbuzyan/taskflow/actions/workflows/tests.yml)

A RESTful task and project management API built with Python, FastAPI, and PostgreSQL.

TaskFlow provides user authentication, project management, task management, and access control. The application follows a layered architecture with separate API endpoints, services, repositories, database models, and Pydantic schemas.

## Features

- User registration and authentication
- JWT-based authentication
- Argon2 password hashing
- Project CRUD operations
- Task CRUD operations
- Task filtering by status and priority
- User-level resource ownership and access control
- PostgreSQL database integration
- Database migrations with Alembic
- Automated API tests with Pytest
- Separate test database

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python 3.13 |
| API | FastAPI |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2 |
| Validation | Pydantic v2 |
| Authentication | JWT, PyJWT |
| Password hashing | Argon2, pwdlib |
| Migrations | Alembic |
| Testing | Pytest, HTTPX |
| Infrastructure | Docker, Docker Compose |

## Architecture

The project uses a layered architecture:

```text
app/
├── api/
│   ├── deps.py
│   └── v1/
│       ├── endpoints/
│       └── router.py
├── core/
│   ├── config.py
│   └── security.py
├── db/
│   ├── base.py
│   └── session.py
├── models/
├── repositories/
├── schemas/
├── services/
└── main.py

alembic/
└── versions/

tests/
├── conftest.py
├── test_auth.py
├── test_health.py
├── test_projects.py
└── test_tasks.py
```

### Architectural layers

- **API:** HTTP endpoints and request handling.
- **Services:** Application business logic.
- **Repositories:** Database access and queries.
- **Models:** SQLAlchemy database models.
- **Schemas:** Pydantic request and response validation.
- **Core:** Application configuration and security.
- **DB:** Database engine and session management.

## API Endpoints

All API endpoints use the `/api/v1` prefix.

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate and obtain a JWT |

### Users

| Method | Endpoint | Description |
|---|---|---|
| GET | `/users/me` | Get current authenticated user |

### Projects

| Method | Endpoint | Description |
|---|---|---|
| POST | `/projects` | Create a project |
| GET | `/projects` | List user's projects |
| GET | `/projects/{project_id}` | Get a project |
| PATCH | `/projects/{project_id}` | Update a project |
| DELETE | `/projects/{project_id}` | Delete a project |

### Tasks

Tasks are nested under projects.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/projects/{project_id}/tasks` | Create a task |
| GET | `/projects/{project_id}/tasks` | List project tasks |
| GET | `/projects/{project_id}/tasks/{task_id}` | Get a task |
| PATCH | `/projects/{project_id}/tasks/{task_id}` | Update a task |
| DELETE | `/projects/{project_id}/tasks/{task_id}` | Delete a task |

Task filtering:

```http
GET /api/v1/projects/1/tasks?status=in_progress&priority=high
```

Available statuses:

- `todo`
- `in_progress`
- `done`

Available priorities:

- `low`
- `medium`
- `high`

## Getting Started

### Requirements

- Python 3.13+
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone <repository-url>
cd taskflow
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file:

```powershell
copy .env.example .env
```

Configure `.env`:

```env
DATABASE_URL=postgresql+psycopg://taskflow:taskflow_dev_password@localhost:5436/taskflow

TEST_DATABASE_URL=postgresql+psycopg://taskflow:taskflow_dev_password@localhost:5436/taskflow_test

JWT_SECRET_KEY=replace_with_a_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use a unique, securely generated JWT secret in your own environment.

### 5. Start PostgreSQL

```bash
docker compose up -d
```

The PostgreSQL container listens on port `5436` on the host.

### 6. Apply database migrations

```bash
alembic upgrade head
```

### 7. Start the API

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## Testing

The project uses Pytest and a separate PostgreSQL test database.

Create the test database once:

```sql
CREATE DATABASE taskflow_test;
```

Run the complete test suite:

```bash
python -m pytest -v
```

The test configuration resets the test database tables around each test. The test database name is checked to prevent accidentally running destructive test cleanup against the main database.

## Security

- Passwords are hashed using Argon2.
- Authentication is handled using JWT access tokens.
- Protected endpoints require valid authentication.
- Users can access only their own projects and tasks.
- Attempts to access resources belonging to other users are rejected.

## Project Status

The current implementation includes authentication, project management, task management, database migrations, and automated tests.

Current automated test suite: **31 passing tests**.

## License

This project is currently provided for portfolio and educational purposes.