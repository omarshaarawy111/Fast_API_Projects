# Fast API Projects

A collection of FastAPI projects demonstrating various features of the FastAPI framework, including RESTful APIs, authentication, database integration, and data validation.

## Projects

### 1. Todo List API (`Todo_List/`)

A comprehensive todo list application with user authentication and authorization. Features include:

- User registration and login with JWT authentication
- CRUD operations for todos
- User-specific todo management
- SQLite database with SQLAlchemy ORM

**Key Features:**
- Secure password hashing with bcrypt
- JWT token-based authentication
- Role-based access control
- Automatic database table creation

### 2. Books API (`Books/`)

A simple book management system using JSON file storage. Features include:

- CRUD operations for books
- Data validation with Pydantic
- Persistent storage in JSON format

**Key Features:**
- Input validation for book attributes
- Rating system (1-5)
- Publication year validation (2000-2030)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/omarshaarawy111/Fast_API_Projects.git
   cd Fast_API_Projects
   ```

2. Install dependencies for each project:

   For Todo List API:
   ```bash
   cd Todo_List
   pip install fastapi uvicorn sqlalchemy pydantic passlib[bcrypt] python-jose[cryptography]
   ```

   For Books API:
   ```bash
   cd ../Books
   pip install fastapi uvicorn pydantic
   ```

## Usage

### Running the Todo List API

1. Navigate to the Todo_List directory:
   ```bash
   cd Todo_List
   ```

2. Run the application:
   ```bash
   uvicorn main:app --reload
   ```

3. Access the API documentation at `http://127.0.0.1:8000/docs`

**Available Endpoints:**
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT token
- `GET /todos/` - Get all todos for authenticated user
- `POST /todos/` - Create a new todo
- `PUT /todos/{todo_id}` - Update a todo
- `DELETE /todos/{todo_id}` - Delete a todo

### Running the Books API

1. Navigate to the Books directory:
   ```bash
   cd Books
   ```

2. Run the application:
   ```bash
   uvicorn books2:app --reload
   ```

3. Access the API documentation at `http://127.0.0.1:8000/docs`

**Available Endpoints:**
- `GET /books` - Get all books
- `GET /books/{book_id}` - Get a specific book
- `GET /books/?rating={rating}` - Get books by rating
- `POST /books` - Create a new book
- `PUT /books/{book_id}` - Update a book
- `DELETE /books/{book_id}` - Delete a book

## Project Structure

```
Fast_API_Projects/
├── Books/
│   ├── books_data.json    # JSON storage for books data
│   └── books2.py          # Books API application
├── Todo_List/
│   ├── database.py        # Database configuration and session management
│   ├── main.py            # Main FastAPI application and router inclusion
│   ├── models.py          # SQLAlchemy models for Users and Todos
│   └── routers/
│       ├── __init__.py
│       ├── auth.py        # Authentication router (register, login)
│       └── todos.py       # Todos CRUD router
└── README.md
```

## Technologies Used

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and Object-Relational Mapping (ORM)
- **Pydantic**: Data validation and settings management
- **SQLite**: Lightweight database for Todo List API
- **JWT**: JSON Web Tokens for authentication
- **PassLib**: Password hashing library
- **Uvicorn**: ASGI server for running FastAPI applications

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

## Author

Omar Shaarawy - [GitHub](https://github.com/omarshaarawy111)</content>
<parameter name="filePath">c:\Users\EGShaaraOm\OneDrive - NESTLE\Attachments\Passion\Fast API\Fast_API_Projects\README.md