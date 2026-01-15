# Task Management System API (FastAPI) — Plan

## Objetivo
Criar do zero um repositório Python com uma API “Task Management System” usando FastAPI, com settings via `pydantic-settings`, CRUD de tasks em memória, importação de PDF, autenticação/usuários em memória com JWT, healthcheck e suíte de testes completa (pytest) passando.

## Escopo

### Setup do projeto
- [x] Criar estrutura de pastas `app/` e `tests/`
- [x] Adicionar arquivos base: `pyproject.toml` (ou `requirements.txt`), `.env.example`, `pytest.ini`, `README.md`

### App e routing
- [x] `app/main.py` com `create_app()` e `app = create_app()`
- [x] Criar `app/api/routes.py` e registrar no app com prefixo `/api`

### Config/Settings
- [x] `app/core/config.py` com `Settings(BaseSettings)` via `pydantic-settings`
  - defaults: `app_name="Task Management API"`, `debug=False`, `database_url="postgresql+psycopg2://postgres:postgres@db:5432/taskdb"`
  - carregar `.env`
  - `get_settings()` com `lru_cache`

### Tasks (CRUD)
- [x] Schemas `TaskCreate`, `TaskUpdate`, `Task`
- [x] Service in-memory para CRUD com IDs incrementais
- [x] Endpoints em `/api/tasks`:
  - `POST /tasks` (201)
  - `GET /tasks` (200)
  - `GET /tasks/{task_id}` (200/404)
  - `PUT /tasks/{task_id}` (200/404)
  - `DELETE /tasks/{task_id}` (204/404)

### Importação PDF
- [x] Dependência `PyPDF2`
- [x] Helper `_extract_lines_from_pdf(upload_file)`
- [x] `POST /api/tasks/import-pdf` validando content-type; criar task por linha; retornar `list[Task]` (201)

### Usuários + Auth (memória)
- [x] Dependências: `python-jose[cryptography]`, `passlib[bcrypt]` (ou pbkdf2), `bcrypt`, `python-multipart`, `email-validator`
- [x] `app/core/security.py` com `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
  - `verify_password`, `get_password_hash`, `create_access_token`
- [x] Schemas `UserCreate`, `UserPublic`, `Token`
- [x] Service in-memory de usuários
- [x] Endpoints:
  - `POST /api/auth/register` (201, 400 duplicado)
  - `POST /api/auth/login` (200 token, 401 falha)
  - `GET /api/users/me` (200, 401 sem token)

### Health
- [x] `GET /api/health -> {"status": "ok"}`

### Docker + Docs
- [x] Adicionar `Dockerfile` (python:3.11-slim) rodando `uvicorn`
- [x] Adicionar `docker-compose.yml` com `db` (postgres:15) e `api` (uvicorn --reload, env_file .env, ports)
- [x] Adicionar `.coveragerc` omitindo `tests/*`
- [x] Atualizar `README.md` com setup local (Windows + dica `pydantic_core._pydantic_core`), como rodar uvicorn, pytest e docker compose

### Testes
- [x] `tests/conftest.py` com `TestClient` e ajuste de `sys.path`
- [x] `tests/test_health.py`
- [x] `tests/test_tasks.py` (CRUD + 404)
- [x] `tests/test_pdf_import.py` (monkeypatch PdfReader + content-type errado)
- [x] `tests/test_auth_users.py` (register ok/duplicado, login ok + /me ok, login falha, /me sem token)
- [x] Garantir `pytest` passando
