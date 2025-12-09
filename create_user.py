# create_user.py

import sqlite3
import sys
from werkzeug.security import generate_password_hash

DB = "regresame.db"

def create_new_user(username, password):
    """Crea un nuevo usuario en la base de datos con la contraseña hasheada."""
    conn = None
    try:
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        password_hash = generate_password_hash(password)

        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password_hash))
        conn.commit()
        print(f"\n✅ Usuario '{username}' creado exitosamente.")
    except sqlite3.IntegrityError:
        print(f"\n❌ Error: El usuario '{username}' ya existe.")
    except Exception as e:
        print(f"\n❌ Ocurrió un error: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("\nUso: python create_user.py <nombre_usuario> <contraseña>")
        print("Ejemplo: python create_user.py recepcion_a clave_secreta_a1")
        sys.exit(1)
    
    user_name = sys.argv[1]
    user_password = sys.argv[2]
    
    create_new_user(user_name, user_password)