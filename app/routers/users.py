from fastapi import APIRouter, Depends
from app.schemas import UserResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserResponse)
def get_me(user: dict = Depends(get_current_user)):
    return user

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, user: dict = Depends(get_current_user)):
    # В учебном контексте просто возвращаем запрошенный ID с ролью текущего юзера
    # или можно имитировать БД. Оставим простую реализацию под ТЗ.
    return {"id": user_id, "role": user["role"]}