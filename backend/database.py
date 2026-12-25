
import os
import mysql.connector
from dotenv import load_dotenv

# Load .env from the MNA project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "mini_notepad_api"),
        port=int(os.getenv("DB_PORT", "3306"))
    )

    return connection
