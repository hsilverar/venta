import os
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://ventas_user:ventas_pass@localhost:5432/ventas"
)

def connect():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
