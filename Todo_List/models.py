# Data models are actual records in database table
# Import base from database.py
from database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey

# Tabble class --> Users
# We inherit from Base to make it a table and we can use it to create tables in database and also to interact with database using python code
class Users(Base):

    # Naming of table --> for alchemy to know the name of table
    __tablename__ = 'users'

    # Create columns (properties) with their data type using Column func
    # Don't forget to import data types from sqlalchemy (import Column, Integer, String, Boolean)
    # Add primary key
    # Add primary key property to be true this will make it auto increment and unique for each record (primary key)
    id = Column(Integer, primary_key=True)
    # Add string columns
    # We use the property of unique = True to make each email is 
    # Make index = True for faster search as they are indexed now
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    first_name = Column(String)
    last_name = Column(String)  
    # This column is for hasahed password so when user enter password it is hashed and sent to be compared with the hasehd password inside database
    # So no chance for hackers to get password from database even if they hack it because it is hashed and not the real password
    # We compare with hashed instead of real text password
    hashed_password = Column(String)
    # Add boolean column with true or 1 default value
    # 0 means not active and 1 for active
    is_active = Column(Boolean, default=True)
    # Add string column
    # This column is for authorization role
    role = Column(String)

# Tabble class --> Todos
# We inherit from Base to make it a table and we can use it to create tables in database and also to interact with database using python code
class Todos(Base):

    # Naming of table --> for alchemy to know the name of table
    __tablename__ = 'todos'

    # Create columns (properties) with their data type using Column func
    # Don't forget to import data types from sqlalchemy (import Column, Integer, String, Boolean)
    # Add primary key
    # Add primary key property to be true this will make it auto increment and unique for each record (primary key)
    # Every primary key is index but not every index is primary key
    # Index for faster search 
    # So primary key is special type of index but it is unique and auto incremented 
    id = Column(Integer, primary_key=True)
    # Add string columns
    title = Column(String)
    description = Column(String)
    priority = Column(Integer)
    # Add boolean column with false or 0 default value
    # 0 means not complete and 1 for complete
    complete = Column(Boolean, default=False)
    # Add foriegn key column 
    # Add foreign key which will be users.id to connect with user table and gonna be owner of task
    # Don't forget to import ForeignKey from sqlalchemy
    owner_id = Column(Integer, ForeignKey("users.id"))
