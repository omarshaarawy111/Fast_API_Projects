# The application of todos
# We put the app here not main.py for better scalability and maintainability to make it more organized and clean
# From our fastaip enviroment import fast api dependencies
from fastapi import APIRouter, Depends, HTTPException, Path, Query
# Import BaseModel from pydantic to create data models for our database records
from pydantic import BaseModel, Field
from starlette import status
# Import Annotated
from typing import Annotated
# Import session from sqlalchemy
from sqlalchemy.orm import Session
# Import database table (Todos)
from models import Todos
# From our database configurations we import engine so we could connect with our database
from database import get_db


# Here we need to devide our endpoints with new title and prefix for this module in the swagger ui
router = APIRouter(
     prefix='/todos',
     tags=['todos']
)

"""
Flow of work
Request through endpoints (GET, POST, PUT and DELETE method)
      │
      ▼
Depedency injection
      │
      ▼
get_db open session which manages database connection known that it is ORM session
      │
      ▼
Create session using db = SessionLocal() so we can connect and do actual operations on database
      │
      ▼
yield gives the session to end point and we pause execution
      │
      ▼
End point of works and gives results
      │
      ▼
Return results
      │
      ▼
Back to finally and close the database connection and finish the execution

"""

# Depends is dependency injection means in programming we do something before we execute something
# Don't forget to import Annotated from typing 
# Annotated helps us to create dependency injection
# Annotated[TYPE OR LIBRARY, METADATA] so parameter is session library and get it throguh this dependency
db_dependency = Annotated[Session, Depends(get_db)]

# Validation class
# When we need to add todo to our ORM models then will passed to database
# Don't forget we will use POST method
# The difference between todo class in models.py and this class that models.py contains the table itself (database) and here we create the records
class TodoRequest(BaseModel):
      # The functionality of this class is to validate the data that we will pass it
      # The inputs of the record
      # And for Add primary key to be true this will make it auto increment and unique for each record 
      # Add validation to our inputs
      # Don't forget to import Field from pydantic 
      # For string we use lenght
      title: str = Field(min_length=3)
      description: str = Field(min_length=3, max_length=100)
      # For numbers we use range greather than and less than ] 0, 6 [
      priority: int = Field(gt=0, lt=6)
      # We don't have to pass complete because it is false by default whenever todo added



# When we need all data from database
@router.get('/', status_code=status.HTTP_200_OK)
async def read_all(db : db_dependency ):
   # Return all data
   # .all to return every thing
   return db.query(Todos).all()

# When we need specific id using dynamic paramter
# We validate the dynamic parameter using Path library first and return 200 in the case of success as it is only get not created (201) not updated, deleted (204) --> no content to return otherwise we return 422
@router.get('/todo/{todo_id}', status_code=status.HTTP_200_OK)
async def read_todo(db: db_dependency, todo_id: int = Path(gt = 0)):
   # Don't forget to validate dynamic paramter path using Path library
   # Pass todo_id as integer to filter the data and get specific todo
   # We use the same syntax but with filter function instead of all to filter data but with filter funciton which is equivelant to WHERE statament
   # Don't forget tablename.columnname to filter data
   # The filter function will lookup through all table rows to get the id and we know it is unique variable so as long as we get it you don't need to coninue searching so we use first() to stop searching after that
   todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
   # Validate data (logic gate) and raise error that happen when date is not valid    
   # Don't forget to import HTTPException
   if todo_model is not None:
      return todo_model
   raise HTTPException(status_code=404, detail='Todo not found') 

# When we need to add new tooo
# Here 201 is equivelant to created and POST
@router.post('/create-todo', status_code=status.HTTP_201_CREATED)
async def create_todo(db: db_dependency, todo_request: TodoRequest):
   # We need to pass db parameter so that we connect with it at the end
   # First we got data --> validation (TodoRequest) --> Create Todo object we pass new todo dictionary to ORM model (Todos) --> save data in session --> commit it to database 
   # As the previous time the Book class was local database and the BookRequest was the validation class 
   # But here we will pass the data from the todo_request class to the database class (ORM) and we will create new record in database
   # mode.dump() is used to unpack these pairs
   new_todo = Todos(**todo_request.model_dump())
   # Add new todo to database
   # We don't add directly to database we add it to session first (ORM) and then commit to save it in database
   # .add() mean we store the new record in session and then we commit to save it in database realistically
   db.add(new_todo)
   # Commit to save it in database
   db.commit()   

# When we need to update todo
# Here 204 is equivelant to updated and PUT (no content to return)
@router.put('/todo/{todo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(db: db_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
      # The order of todo_request need to be before path paramter validation
      # The class of creation is the same class of update as we need the same validation for both creation and update
      # First we got data --> validation (Todo Request) --> search by id
      # The difference than previous one (books) we went to url then pass id within inputs then search with it
      # Here part of inputs (id) is dynamic paramter not part of PUT body
      # So id need validation gate as it is dynamic parameter and logic gate to validate its existance
      # Search
      update_todo = db.query(Todos).filter(Todos.id == todo_id).first()
      # Validate data (logic gate) and raise error that happen when date is not valid
      # We pass validation gate 
      if update_todo is None:
         raise HTTPException(status_code=404, detail='Todo not found')
      # Update data (enhance the record with new data)
      # Update the record with new data for each column instead of (**todo_request.model_dump()) as it creates new record with new id (auto incremental id) 
      # Or save the same id but identical to old record
      update_todo.title = todo_request.title
      update_todo.description = todo_request.description
      update_todo.priority = todo_request.priority
      update_todo.complete = todo_request.complete
      # Add new todo to database
      # We don't add directly to database we add it to session first (ORM) and then commit to save it in database
      db.add(update_todo)
      # Commit to save it in database
      db.commit()   

# When we need to add delete todo
# Here 204 is equivelant to deleted and DELETE (no content to return)
@router.delete('/todo/{todo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(db: db_dependency, todo_id: int = Path(gt=0)):
      # First we search by id and delete it
      # Not recommended to use .delete() as it breaks the concept of logic gate it will always return object so no validation of logic gonna happen
      # Because if id not found it returns 0 so None will never be catched
      # So it is better to search first --> validate --> delete
      delete_todo = db.query(Todos).filter(Todos.id == todo_id).first() 
      # Validate data (logic gate) and raise error that happen when date is not valid
      # We pass validation gate 
      if delete_todo is None:
         raise HTTPException(status_code=404, detail='Todo not found')
      # Delete data (delete the record)
      db.delete(delete_todo)
      # Commit to save it in database
      db.commit()   