# Root file
# Main will include all routers and run the app
# From our fastaip enviroment import fast api dependencies
from fastapi import FastAPI
# Import modely.py file
import models
# Import auth 
from routers import auth, todos
# From our database configurations we import engine so we could connect with our database
from database import engine

# Create object of fast api
app = FastAPI()

"""
Flow of work
main.py starts
      │
      ▼
import models
      │
      ▼
models imports Base
      │
      ▼
models define ORM tables
      │
      ▼
Tables stored inside Base.metadata
      │
      ▼
create_all(bind=engine)
      │
      ▼
SQLAlchemy reads metadata
      │
      ▼
Connects using engine
      │
      ▼
Creates tables in SQLite

"""
# This happen all behind scene for fast api app using SQLITE 
# Don't forget when run new file to select the interpreter first
# This is random if not todos exist
# Each time you add extra tables to models in models.py it compares it with databse and add the extra tables
# Be careful that create_all is the mid layer between python world and sql world
models.Base.metadata.create_all(bind=engine)

# Include routers (auth, todos)
app.include_router(auth.router)
app.include_router(todos.router)