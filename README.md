# Mini Notes API

A full-stack note-taking application built using Python, FastAPI, MySQL, HTML, CSS, and JavaScript.

Mini Notes API allows users to register, log in securely, and manage their personal notes. Each user's notes are protected through JWT-based authentication and user-level authorization.

## Features

- **User Registration:** Create an account using name, email, and password.
- **User Login:** Authenticate users using email and password.
- **Password Hashing:** Secure password storage using Argon2.
- **JWT Authentication:** Protect API endpoints using JSON Web Tokens.
- **Create Notes:** Add notes with a title and content.
- **View Notes:** Retrieve all notes belonging to the logged-in user.
- **View Single Note:** Retrieve an individual note.
- **Update Notes:** Edit existing notes.
- **Delete Notes:** Delete personal notes.
- **User Authorization:** Prevent users from accessing or modifying other users' notes.
- **Input Validation:** Validate user registration and note data.
- **Responsive Frontend:** Use the application on desktop and mobile devices.

## Technologies Used

### Backend
- Python
- FastAPI
- Pydantic
- PyJWT
- Argon2 Password Hashing (pwdlib)
- python-dotenv

### Database
- MySQL

### Frontend
- HTML5
- CSS3
- JavaScript
- Fetch API

### Tools
- PyCharm
- Swagger UI
- Git
- GitHub

## Project Structure

```text
MNA/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── test_db.py
│   └── testdb.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   ├── login.html
│   ├── login.css
│   ├── login.js
│   ├── register.html
│   └── register.js
│
├── .env
├── .gitignore
└── README.md
```

## Database Setup

Create the MySQL database:

```sql
CREATE DATABASE mini_notepad_api;
USE mini_notepad_api;
```

Create the users table:

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Create the notes table:

```sql
CREATE TABLE notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    content TEXT NOT NULL,
    user_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## Environment Variables

Create a `.env` file in the project root directory.

Add your own database credentials and a securely generated JWT secret:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=mini_notepad_api

JWT_SECRET_KEY=your_secure_secret_key
```

**Important:** Never upload your `.env` file or expose your database password or JWT secret publicly.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/devkarhansraj2579-sketch/Mini-Notes-API.git
cd Mini-Notes-API
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn mysql-connector-python python-dotenv "PyJWT" "pwdlib[argon2]" email-validator
```

### 4. Configure MySQL

Create the database and tables using the SQL commands above.

Configure your `.env` file with your own credentials.

### 5. Run the backend

Navigate to the backend folder:

```bash
cd backend
```

Start the FastAPI server:

```bash
uvicorn main:app --reload --port 8000
```

### 6. Access the API documentation

Open:

http://127.0.0.1:8000/docs

Swagger UI allows you to test the API endpoints.

### 7. Run the frontend

Open the `frontend` folder using a local development server, such as VS Code Live Server.

Make sure the frontend API URL points to your running backend.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status |
| POST | `/register` | Register a new user |
| POST | `/login` | Log in |
| GET | `/me` | Get current user |
| POST | `/notes` | Create a note |
| GET | `/notes` | Get all personal notes |
| GET | `/notes/{note_id}` | Get a specific note |
| PUT | `/notes/{note_id}` | Update a note |
| DELETE | `/notes/{note_id}` | Delete a note |

Protected endpoints require a valid JWT access token.

## Security Implementation

- Passwords are hashed using Argon2 instead of being stored as plain text.
- JWT tokens are used for authentication.
- Protected API routes verify the logged-in user.
- Notes are associated with individual user IDs.
- Database queries check ownership before retrieving, updating, or deleting individual notes.
- Pydantic validates incoming data.
- Environment variables keep sensitive configuration outside the source code.

## Testing

The application was tested for:

- User registration and login.
- Valid and invalid credentials.
- Duplicate email registration.
- Input validation.
- JWT authentication and invalid token handling.
- Creating, retrieving, updating, and deleting notes.
- Preventing unauthorized access to another user's notes.
- Frontend login, logout, refresh, and protected dashboard access.
- Responsive frontend behavior on mobile devices.

## Future Improvements

- Deploy the application online.
- Add a search and filtering feature.
- Add note categories and tags.
- Improve the user interface.
- Add automated backend tests.

## Author

**Hansraj Devkar**

GitHub: https://github.com/devkarhansraj2579-sketch

Project: [Mini Notes API](https://github.com/devkarhansraj2579-sketch/Mini-Notes-API)
