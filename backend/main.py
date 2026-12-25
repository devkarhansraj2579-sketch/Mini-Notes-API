
import os
import jwt

from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    HTTPException,
    Depends
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    field_validator
)

from pwdlib import PasswordHash

from mysql.connector import Error, IntegrityError

from database import get_connection


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing. Check your .env file."
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# ==========================================
# CREATE FASTAPI APPLICATION
# ==========================================

app = FastAPI(title="Mini Notes API")

password_hash = PasswordHash.recommended()

security = HTTPBearer(auto_error=False)


# ==========================================
# CORS CONFIGURATION
# ==========================================

allowed_origins = [
    "http://localhost:63342",
    "http://127.0.0.1:5500",
    "http://localhost:5500"
]

# Add deployed frontend URL through environment variable.
frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"]
)


# ==========================================
# PYDANTIC MODELS
# ==========================================

class Note(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=10000)

    @field_validator("title", "content")
    @classmethod
    def prevent_empty_spaces(cls, value):
        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot contain only spaces."
            )

        return value


class UserRegister(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("name")
    @classmethod
    def prevent_empty_name(cls, value):
        value = value.strip()

        if not value:
            raise ValueError(
                "Name cannot contain only spaces."
            )

        return value


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# ==========================================
# HOME API
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to Mini Notes API",
        "status": "Running Successfully"
    }


# ==========================================
# USER REGISTRATION API
# ==========================================

@app.post("/register")
def register_user(user: UserRegister):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (str(user.email),)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        hashed_password = password_hash.hash(user.password)

        query = """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (user.name, str(user.email), hashed_password)
        )

        connection.commit()

        return {
            "message": "User registered successfully!",
            "user_id": cursor.lastrowid,
            "name": user.name,
            "email": str(user.email)
        }

    except IntegrityError:
        if connection is not None:
            connection.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    except Error as error:
        if connection is not None:
            connection.rollback()

        print(f"Database query error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to register user. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# USER LOGIN API
# ==========================================

@app.post("/login")
def login_user(user: UserLogin):

    connection = None
    cursor = None

    try:
        print("STEP 1: Starting login")

        connection = get_connection()
        print("STEP 2: Database connected")

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (str(user.email),)
        )
        print("STEP 3: SQL query executed")

        existing_user = cursor.fetchone()
        print("STEP 4: User fetched:", existing_user is not None)

        if existing_user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        print("STEP 5: Verifying password")

        is_valid = password_hash.verify(
            user.password,
            existing_user["password_hash"]
        )
        print("PASSWORD MATCH:", is_valid)
        print("STEP 6: Password verification:", is_valid)

        if not is_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        expiration = datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

        token_data = {
            "sub": str(existing_user["id"]),
            "exp": expiration
        }

        access_token = jwt.encode(
            token_data,
            SECRET_KEY,
            algorithm=ALGORITHM
        )

        print("STEP 7: JWT generated")

        return {
            "message": "Login successful!",
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": existing_user["id"],
                "name": existing_user["name"],
                "email": existing_user["email"]
            }
        }

    except HTTPException:
        raise

    except Exception as error:
        print("LOGIN ERROR:", type(error).__name__, str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to login. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# AUTHENTICATION: GET CURRENT USER
# ==========================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, name, email
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )

        current_user = cursor.fetchone()

        if current_user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return current_user

    except Error as error:
        print(f"Authentication database error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to verify user. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# GET CURRENT USER PROFILE
# ==========================================

@app.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):

    return {
        "message": "Authentication successful!",
        "user": current_user
    }


# ==========================================
# API 1: CREATE A NOTE
# ==========================================

@app.post("/notes")
def create_note(
    note: Note,
    current_user: dict = Depends(get_current_user)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO notes (title, content, user_id)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (note.title, note.content, current_user["id"])
        )

        connection.commit()

        return {
            "message": "Note created successfully",
            "note_id": cursor.lastrowid,
            "user_id": current_user["id"]
        }

    except Error as error:
        if connection is not None:
            connection.rollback()

        print(f"Database error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Database error occurred."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# API 2: GET ALL NOTES
# ==========================================

@app.get("/notes")
def get_notes(
    current_user: dict = Depends(get_current_user)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM notes
            WHERE user_id = %s
            ORDER BY id DESC
        """

        cursor.execute(
            query,
            (current_user["id"],)
        )

        return cursor.fetchall()

    except Error as error:
        print(f"Database query error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch notes. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# API 3: GET A SINGLE NOTE
# ==========================================

@app.get("/notes/{note_id}")
def get_note(
    note_id: int,
    current_user: dict = Depends(get_current_user)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM notes
            WHERE id = %s AND user_id = %s
        """

        cursor.execute(
            query,
            (note_id, current_user["id"])
        )

        note = cursor.fetchone()

        if note is None:
            raise HTTPException(
                status_code=404,
                detail="Note not found"
            )

        return note

    except Error as error:
        print(f"Database query error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to fetch note. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# API 4: UPDATE A NOTE
# ==========================================

@app.put("/notes/{note_id}")
def update_note(
    note_id: int,
    note: Note,
    current_user: dict = Depends(get_current_user)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            UPDATE notes
            SET title = %s, content = %s
            WHERE id = %s AND user_id = %s
        """

        cursor.execute(
            query,
            (
                note.title,
                note.content,
                note_id,
                current_user["id"]
            )
        )

        if cursor.rowcount == 0:

            cursor.execute(
                """
                SELECT id
                FROM notes
                WHERE id = %s AND user_id = %s
                """,
                (note_id, current_user["id"])
            )

            existing_note = cursor.fetchone()

            if existing_note is None:
                raise HTTPException(
                    status_code=404,
                    detail="Note not found"
                )

        connection.commit()

        return {
            "message": "Note updated successfully!",
            "note_id": note_id
        }

    except Error as error:
        if connection is not None:
            connection.rollback()

        print(f"Database query error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to update note. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# API 5: DELETE A NOTE
# ==========================================

@app.delete("/notes/{note_id}")
def delete_note(
    note_id: int,
    current_user: dict = Depends(get_current_user)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            DELETE FROM notes
            WHERE id = %s AND user_id = %s
        """

        cursor.execute(
            query,
            (note_id, current_user["id"])
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Note not found"
            )

        connection.commit()

        return {
            "message": "Note deleted successfully!",
            "note_id": note_id
        }

    except Error as error:
        if connection is not None:
            connection.rollback()

        print(f"Database query error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to delete note. Please try again later."
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
