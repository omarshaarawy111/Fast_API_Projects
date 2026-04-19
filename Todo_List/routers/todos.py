from fastapi import APIRouter, Depends, HTTPException, Path, Query

from pydantic import BaseModel, Field

from starlette import status

from typing import Annotated

from sqlalchemy.orm import Session

from models import Todos

from database import get_db

router = APIRouter(

     prefix='/todos',

     tags=['todos']

)

# Depends is dependency injection
db_dependency = Annotated[Session, Depends(get_db)]

class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)



@router.get('/', status_code=status.HTTP_200_OK)
async def read_all(db : db_dependency ):
   return db.query(Todos).all()

@router.get('/todo/{todo_id}', status_code=status.HTTP_200_OK)
async def read_todo(db: db_dependency, todo_id: int = Path(gt = 0)):
   todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
   if todo_model is not None:
      return todo_model
   raise HTTPException(status_code=404, detail='Todo not found') 

@router.post('/create-todo', status_code=status.HTTP_201_CREATED)
async def create_todo(db: db_dependency, todo_request: TodoRequest):
   new_todo = Todos(**todo_request.model_dump())
   db.add(new_todo)
   db.commit()   

@router.put('/todo/{todo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(db: db_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
      todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
      if todo_model is None:
         raise HTTPException(status_code=404, detail='Todo not found')
      todo_model.title = todo_request.title
      todo_model.description = todo_request.description
      todo_model.priority = todo_request.priority
      todo_model.complete = todo_request.complete
      db.add(todo_model)
      db.commit()   

@router.delete('/todo/{todo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(db: db_dependency, todo_id: int = Path(gt=0)):
      delete_model = db.query(Todos).filter(Todos.id == todo_id).first() 
      if delete_model is None:
         raise HTTPException(status_code=404, detail='Todo not found')
      db.delete(delete_model)
      db.commit()   