
from fastapi import FastAPI,HTTPException,status
from pydantic import BaseModel

app = FastAPI()

class TaskCreate(BaseModel):
    title: str
    description: str
    completed: bool


tasks = [
    {"id": 1, "title": "Task 1", "description": "This is task 1", "completed": False},
    {"id": 2, "title": "Task 2", "description": "This is task 2", "completed": True},
    {"id": 3, "title": "Task 3", "description": "This is task 3", "completed": False}
]


@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/tasks")
async def get_all_tasks():
    return tasks

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    return {"item_id": item_id}


@app.get("/tasks/{task_id}")
async def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    # return {"error": "Task not found"} If we do this , we get the status code as 200 even if the task is not found instead of 404 , so we wrote the below line
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")


@app.post("/tasks",status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate):
    new_task = {
        "id": len(tasks) + 1,
        "title": task.title,
        "description": task.description,
        "completed": task.completed
    }

    tasks.append(new_task)

    return new_task


@app.put("/tasks/{task_id}")
async def update_task(task_id: int, task: TaskCreate):
    for existing_task in tasks:
        if existing_task["id"] == task_id:
            existing_task["title"] = task.title
            existing_task["description"] = task.description
            existing_task["completed"] = task.completed
            return existing_task

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

@app.delete("/tasks/{task_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int):
    for existing_task in tasks:
        if existing_task["id"] == task_id:
            tasks.remove(existing_task)
            return

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")