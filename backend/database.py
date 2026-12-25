
import os
import mysql.connector
from dotenv import load_dotenv

# Load .env from the MNA project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# CA certificate path
CA_CERT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ca.pem")


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT", "4000")),

        # TiDB SSL configuration
        ssl_ca=CA_CERT,
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    return connection
