# Task Management API (FastAPI)

API simples de gerenciamento de tarefas (CRUD em memória), importação via PDF, autenticação JWT e healthcheck.

## Requisitos
- Python **3.11**
- (Opcional) Docker + Docker Compose

## Setup local (venv)

### Windows (PowerShell)
> Dica: se você trocou de versão do Python, ou está vendo erros do tipo `ModuleNotFoundError: pydantic_core._pydantic_core`, recrie a venv do zero (dependências com wheels binários podem ficar incompatíveis).

```powershell
# remover venv antiga (se existir)
Remove-Item -Recurse -Force .venv

# criar e ativar venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# instalar dependências (inclui dev)
pip install -U pip
pip install -e ".[dev]"
```

### Linux/macOS (bash)
```bash
rm -rf .venv
python -m venv .venv
source .venv/bin/activate

pip install -U pip
pip install -e ".[dev]"
```

## Rodar a API (Uvicorn)
```bash
uvicorn app.main:app --reload
```

- API base: `http://127.0.0.1:8000/api`
- Swagger UI: `http://127.0.0.1:8000/docs`

## Rodar testes
```bash
pytest
```

Cobertura (já configurada no `pyproject.toml`):
```bash
pytest --cov=app --cov-report=term-missing
```

## Rodar com Docker Compose

1) Crie seu `.env` (pode copiar do exemplo):
```bash
cp .env.example .env
```

2) Suba os serviços (API + Postgres):
```bash
docker compose up --build
```

- API: `http://localhost:8000/api`
- Postgres: `localhost:5432` (user: `postgres`, password: `postgres`, db: `taskdb`)

Observações:
- O Postgres é fornecido para compor ambiente, mas **a aplicação atual usa armazenamento em memória** (não persiste tasks no banco).
- No compose, o serviço `api` roda com `--reload` e monta o diretório do projeto no container para desenvolvimento.
