import sqlite3

conn = sqlite3.connect("regresame.db")
cursor = conn.cursor()

# TABLA DE USUARIOS
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);
""")

# TABLA DE OBJETOS
cursor.execute("""
CREATE TABLE IF NOT EXISTS objects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    location TEXT,
    date_found TEXT,
    owner_name TEXT,
    status TEXT DEFAULT 'encontrado'
);
""")

conn.commit()
conn.close()

print("Tablas creadas con éxito.")
