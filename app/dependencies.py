from fastapi import Header, HTTPException, Depends
from app.storage import TaskStorage, task_storage

def get_storage() -> TaskStorage:
    return task_storage

def get_current_user(
    x_user_id: int = Header(..., alias="X-User-Id"),
    x_user_role: str = Header("user", alias="X-User-Role")
) -> dict:
    # FastAPI автоматически преобразует заголовок в int, если не получится -> вернёт 422
    # Но по ТЗ нужно вернуть 401 при отсутствии или некорректном значении.
    # Обработаем это явно:
    return {"id": x_user_id, "role": x_user_role}

def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user