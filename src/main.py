from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel

DATABASE_URL = "sqlite:///./tasks.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    completed = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: str
    completed: bool

class TaskRead(TaskCreate):
    id: int
    completed: bool

    class Config:
        from_attributes = True

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/tasks/", response_model=TaskRead)
def create_task(data: TaskCreate, db: Session = Depends(get_db)):
    task = Task(title=data.title)
    db.add(task); db.commit(); db.refresh(task)
    return task

@app.get("/tasks/{id}", response_model=TaskRead)
def read_task(id: int, db: Session = Depends(get_db)):
    task = db.get(Task, id)
    if not task:
        raise HTTPException(404)
    return task

@app.put("/tasks/{id}", response_model=TaskRead)
def update_task(id: int, data: TaskUpdate, db: Session = Depends(get_db)):
    task = db.get(Task, id)
    if not task:
        raise HTTPException(404)
    task.title, task.completed = data.title, data.completed
    db.commit(); db.refresh(task)
    return task

@app.delete("/tasks/{id}", status_code=204)
def delete_task(id: int, db: Session = Depends(get_db)):
    task = db.get(Task, id)
    if not task:
        raise HTTPException(404)
    db.delete(task); db.commit()
