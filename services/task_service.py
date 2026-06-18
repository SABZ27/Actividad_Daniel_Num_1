from fastapi import HTTPException, status                                                                                                                                                                                                                 #SABZ IS HERE
from sqlalchemy.orm import Session

from models.task_model import Task
from models.user_model import User
from repositories.task_repository import TaskRepository
from schemas.task_schema import TaskCreate, TaskUpdate, TaskResponse


VALID_STATUSES = ["pending", "in_progress", "done"]
VALID_PRIORITIES = ["low", "medium", "high"]

ALLOWED_TRANSITIONS = {
    "pending": ["in_progress"],
    "in_progress": ["done"],
    "done": [],
}


class TaskService:
    def __init__(self, db: Session):
        self.task_repository = TaskRepository(db)

    def get_my_tasks(self, current_user: User) -> list[Task]:
        return self.task_repository.get_all_by_owner(current_user.id)

    def get_my_task(self, task_id: int, current_user: User) -> Task:
        task = self.task_repository.get_by_id_and_owner(
            task_id, current_user.id
        )
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La tarea no fue encontrada",
            )
        return task

    def create_task(self, task_data: TaskCreate, current_user: User) -> Task:
        if task_data.priority not in VALID_PRIORITIES:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Prioridad inválida. Valores válidos: {VALID_PRIORITIES}",
            )

        new_task = Task(
            title=task_data.title,
            description=task_data.description,
            priority=task_data.priority,
            owner_id=current_user.id,
        )
        return self.task_repository.create(new_task)

    def update_task(
        self, task_id: int, task_data: TaskUpdate, current_user: User
    ) -> Task:
        task = self.get_my_task(task_id, current_user)

        if task_data.status is not None:
            if task_data.status not in VALID_STATUSES:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Estado inválido. Valores válidos: {VALID_STATUSES}",
                )
            allowed = ALLOWED_TRANSITIONS.get(task.status, [])
            if task_data.status != task.status and task_data.status not in allowed:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"No se puede cambiar de '{task.status}' a '{task_data.status}'. "
                           f"Transiciones permitidas desde '{task.status}': {allowed}",
                )
            task.status = task_data.status

        if task_data.title is not None:
            task.title = task_data.title
        if task_data.description is not None:
            task.description = task_data.description
        if task_data.priority is not None:
            if task_data.priority not in VALID_PRIORITIES:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Prioridad inválida. Valores válidos: {VALID_PRIORITIES}",
                )
            task.priority = task_data.priority

        return self.task_repository.update(task)

    def delete_task(self, task_id: int, current_user: User) -> None:
        task = self.get_my_task(task_id, current_user)
        self.task_repository.delete(task)