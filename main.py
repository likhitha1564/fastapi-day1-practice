
from typing import Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Session, create_engine, select

app = FastAPI()


# Model for receiving task data from the API
class TaskCreate(BaseModel):
    title: str
    description: str
    completed: bool


# Database table model
class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: str
    completed: bool


# Database configuration
sqlite_url = "sqlite:///tasks.db"
engine = create_engine(sqlite_url, echo=True)


# Create database tables
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# Old in-memory list.
# tasks = [
#     {"id": 1, "title": "Task 1", "description": "This is task 1", "completed": False},
#     {"id": 2, "title": "Task 2", "description": "This is task 2", "completed": True},
#     {"id": 3, "title": "Task 3", "description": "This is task 3", "completed": False}
# ]


@app.get("/")
async def root():
    return {"message": "Hello World"}


# GET all tasks from SQLite database
@app.get("/tasks")
def get_all_tasks():
    with Session(engine) as session:
        tasks = session.exec(select(Task)).all()
        return tasks


@app.get("/items/{item_id}")
async def get_item(item_id: int):
    return {"item_id": item_id}


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    with Session(engine) as session:
        task = session.get(Task, task_id)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        return task

# POST a new task into SQLite database
@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    with Session(engine) as session:
        db_task = Task.model_validate(task)
        session.add(db_task)
        session.commit()
        session.refresh(db_task)
        return db_task


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskCreate):
    with Session(engine) as session:
        db_task = session.get(Task, task_id)

        if not db_task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        task_data = task.model_dump()

        db_task.title = task_data["title"]
        db_task.description = task_data["description"]
        db_task.completed = task_data["completed"]

        session.add(db_task)
        session.commit()
        session.refresh(db_task)

        return db_task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with Session(engine) as session:
        task = session.get(Task, task_id)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        session.delete(task)
        session.commit()

        return {"message": "Task deleted successfully"}