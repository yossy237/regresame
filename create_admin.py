import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("regresame.db")
cursor = conn.cursor()

username = "admin"
password = generate_password_hash("1234")

cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))

conn.commit()
conn.close()

print("Usuario administrador creado: admin / 1234")
