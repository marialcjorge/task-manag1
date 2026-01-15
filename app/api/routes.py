from __future__ import annotations

from datetime import timedelta
from io import BytesIO

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from PyPDF2 import PdfReader

from app.core.config import get_settings
from app.core.security import ALGORITHM, SECRET_KEY, create_access_token
from app.schemas.task import Task, TaskCreate, TaskUpdate
from app.schemas.user import Token, UserCreate, UserPublic
from app.services.tasks import task_service
from app.services.users import user_service

router = APIRouter()

# --- Health ---


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# --- Tasks CRUD ---


@router.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    return task_service.create(payload)


@router.get("/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    return task_service.list()


@router.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    task = task_service.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskUpdate) -> Task:
    task = task_service.update(task_id, payload)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    ok = task_service.delete(task_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Task not found")
    return None


# --- PDF import ---


def _extract_lines_from_pdf(upload_file: UploadFile) -> list[str]:
    content = upload_file.file.read()
    reader = PdfReader(BytesIO(content))
    lines: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        for line in text.splitlines():
            line = line.strip()
            if line:
                lines.append(line)
    return lines


@router.post("/tasks/import-pdf", response_model=list[Task], status_code=status.HTTP_201_CREATED)
def import_tasks_pdf(file: UploadFile = File(...)) -> list[Task]:
    if file.content_type not in {"application/pdf", "application/x-pdf"}:
        raise HTTPException(status_code=400, detail="Invalid content type")

    lines = _extract_lines_from_pdf(file)
    created: list[Task] = []
    for line in lines:
        created.append(task_service.create(TaskCreate(title=line)))
    return created


# --- Auth + users (in-memory) ---

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def _get_current_user(token: str = Depends(oauth2_scheme)) -> UserPublic:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    rec = user_service.get_by_username(username)
    if rec is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return UserPublic(username=rec.username, email=rec.email)


@router.post("/auth/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate) -> UserPublic:
    rec = user_service.register(payload.username, str(payload.email), payload.password)
    if rec is None:
        raise HTTPException(status_code=400, detail="Username already registered")
    return UserPublic(username=rec.username, email=rec.email)


@router.post("/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    rec = user_service.authenticate(form_data.username, form_data.password)
    if rec is None:
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    settings = get_settings()
    access_token = create_access_token(
        data={"sub": rec.username},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=access_token, token_type="bearer")


@router.get("/users/me", response_model=UserPublic)
def me(current_user: UserPublic = Depends(_get_current_user)) -> UserPublic:
    return current_user
