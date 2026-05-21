from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas import TaskCreate, TaskResponse, TaskUpdateStatus
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(payload: TaskCreate, storage: TaskStorage = Depends(get_storage), user: dict = Depends(get_current_user)):
    return storage.add(user["id"], payload.model_dump())

@router.get("/", response_model=list[TaskResponse])
def list_tasks(
    status: str = Query(None),
    min_priority: int = Query(None),
    storage: TaskStorage = Depends(get_storage),
    user: dict = Depends(get_current_user)
):
    tasks = [t for t in storage.list() if t["owner_id"] == user["id"]]
    if status:
        tasks = [t for t in tasks if t["status"] == status]
    if min_priority is not None:
        tasks = [t for t in tasks if t["priority"] >= min_priority]
    return tasks

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, storage: TaskStorage = Depends(get_storage), user: dict = Depends(get_current_user)):
    task = storage.get(task_id)
    if not task or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_status(task_id: int, payload: TaskUpdateStatus, storage: TaskStorage = Depends(get_storage), user: dict = Depends(get_current_user)):
    task = storage.get(task_id)
    if not task or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return storage.update(task_id, {"status": payload.status})

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, storage: TaskStorage = Depends(get_storage), user: dict = Depends(get_current_user)):
    task = storage.get(task_id)
    if not task or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)