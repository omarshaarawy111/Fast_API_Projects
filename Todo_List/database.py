# Location and database configurations
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Database URL
# Define type of database and the location will be at the same folder
# Make the name todosapp.db as the table inside callde todo so no confusion happens
SQLALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db'

# Create engine (the connection layer to the database)
# Engine is the starting point for any SQLAlchemy application that wants to interact with a database
# Create new var engine and arguments to define some kind of connection of database
# chek_same_thread this allows SQLite to be used across different threads in FastAPI
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={'check_same_thread': False})

# Create session factory
# Session is the ORM's handle to the database, allowing you to perform operations like querying 
# Here we can generate actual sessions
# We make any automatic method to disabled to make every thing manually
# bind is the engine we created to connect with database
SessionLocal = sessionmaker(autocommit = False, autoflush=False, bind=engine)

# This is base class for ORM models
Base = declarative_base()

# After creating tabels now we need to fetch the records of the database
def get_db():
    # We need to create session first to manage database connection known that it is ORM session
    # SessionLocal() there is already var = func so syntax will be var()
    db = SessionLocal()
    try:
      yield db
    finally:
      # After the response close the session to save memory
      db.close()