from fastapi import APIRouter, Depends, HTTPException
from app.schemas import StatsResponse
from app.dependencies import require_admin, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats", response_model=StatsResponse)
def get_stats(storage: TaskStorage = Depends(get_storage), _= Depends(require_admin)):
    tasks = storage.list()
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for t in tasks:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1
    return {"total_tasks": len(tasks), "by_status": by_status}

@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(task_id: int, storage: TaskStorage = Depends(get_storage), _= Depends(require_admin)):
    if not storage.get(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)