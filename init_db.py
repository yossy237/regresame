import sqlite3
from werkzeug.security import generate_password_hash

DB = "regresame.db"

schema = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS objects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    location TEXT,
    date_found TEXT,
    status TEXT NOT NULL DEFAULT 'encontrado',
    owner_name TEXT
);
"""

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.executescript(schema)

    # Usuario administrador por defecto
    try:
        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("admin", generate_password_hash("admin123"))
        )
    except sqlite3.IntegrityError:
        pass

    conn.commit()
    conn.close()
    print("Base de datos creada correctamente.")

if __name__ == "__main__":
    init_db()
