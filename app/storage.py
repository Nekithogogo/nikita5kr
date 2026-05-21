from typing import Dict, Any, Optional  # ← Добавили Optional сюда!

class TaskStorage:
    def __init__(self):
        self.tasks: Dict[int, Dict[str, Any]] = {}
        self.next_id = 1

    def add(self, owner_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        task = {"id": self.next_id, "owner_id": owner_id, **data}
        self.tasks[self.next_id] = task
        self.next_id += 1
        return task

    def get(self, task_id: int) -> Optional[Dict[str, Any]]:  # ← Теперь Optional известен
        return self.tasks.get(task_id)

    def update(self, task_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if task_id in self.tasks:
            self.tasks[task_id].update(data)
            return self.tasks[task_id]
        return None

    def delete(self, task_id: int) -> bool:
        return self.tasks.pop(task_id, None) is not None

    def list(self) -> list[dict]:
        return list(self.tasks.values())

    def clear(self):
        self.tasks.clear()
        self.next_id = 1

task_storage = TaskStorage()