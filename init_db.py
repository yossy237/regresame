# init_db.py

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

    # Usuario administrador por defecto. CAMBIA ESTA CONTRASEÑA.
    admin_username = "admin"
    admin_password_hash = generate_password_hash("admin123")
    
    try:
        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (admin_username, admin_password_hash)
        )
        print(f"Usuario administrador por defecto creado: {admin_username} / admin123")
    except sqlite3.IntegrityError:
        print("El usuario administrador ya existe.")

    conn.commit()
    conn.close()
    print("Base de datos creada o inicializada correctamente.")

if __name__ == "__main__":
    init_db()