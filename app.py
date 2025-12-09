from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import check_password_hash, generate_password_hash
import database
from database import query_db, execute_db
from config import SECRET_KEY 
from database import close_connection

app = Flask(__name__)
app.secret_key = SECRET_KEY 

close_connection(app) 

# ==================================
#   UTILIDAD GLOBAL PARA TEMPLATES
# ==================================

def get_antiguos_count():
    """Calcula y retorna el número de objetos encontrados hace más de 1 año."""
    if "user_id" in session:
        antiguos_count = query_db(
            """
            SELECT COUNT(*) AS c 
            FROM objects 
            WHERE julianday(strftime('%Y-%m-%d', 'now')) - julianday(date_found) > 365
              AND status = 'encontrado'
            """,
            one=True,
        )["c"]
        return antiguos_count
    return 0

@app.context_processor
def inject_global_data():
    """Inyecta 'antiguos_count' en todas las plantillas si el usuario está logueado."""
    return {'antiguos_count': get_antiguos_count()}


# ==========================
#       LOGIN & LOGOUT
# ==========================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = query_db("SELECT * FROM users WHERE username = ?", [username], one=True)

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Bienvenido, {user['username']}")
            return redirect(url_for("index"))

        flash("Usuario o contraseña incorrectos")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ==========================
#       PÁGINA PRINCIPAL
# ==========================
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return redirect(url_for("list_objects"))


# ==========================
#       REGISTRAR OBJETO
# ==========================
@app.route("/objects/new", methods=["GET", "POST"])
def register_object():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description")
        location = request.form.get("location")
        date_found = request.form.get("date_found")

        try:
            execute_db(
                "INSERT INTO objects (name, description, location, date_found) VALUES (?, ?, ?, ?)",
                (name, description, location, date_found),
            )
            flash("Objeto registrado correctamente")
        except Exception as e:
            flash(f"Error al registrar objeto: {e}", "danger")
        
        return redirect(url_for("list_objects"))

    return render_template("register_object.html")


# ==========================
#       EDITAR OBJETO
# ==========================
@app.route("/objects/<int:obj_id>/edit", methods=["GET", "POST"])
def edit_object(obj_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    obj = query_db("SELECT * FROM objects WHERE id = ?", [obj_id], one=True)
    if not obj:
        flash("Objeto no encontrado", "danger")
        return redirect(url_for("list_objects"))

    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description")
        location = request.form.get("location")
        date_found = request.form.get("date_found")

        try:
            execute_db(
                """
                UPDATE objects SET 
                    name = ?, description = ?, location = ?, date_found = ?
                WHERE id = ?
                """,
                (name, description, location, date_found, obj_id),
            )
            flash("Objeto actualizado correctamente")
        except Exception as e:
            flash(f"Error al actualizar objeto: {e}", "danger")
        
        return redirect(url_for("list_objects"))

    return render_template("edit_object.html", obj=obj)


# ==========================
#       ELIMINAR OBJETO (Individual) 
# ==========================
@app.route("/objects/<int:obj_id>/delete", methods=["POST"])
def delete_object(obj_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    # Nota: Usamos esta ruta tanto para la lista principal como para la lista de reportes
    try:
        obj = query_db("SELECT id FROM objects WHERE id = ?", [obj_id], one=True)
        if not obj:
            flash("Error: Objeto no encontrado.", "danger")
            return redirect(url_for("list_objects")) 

        execute_db("DELETE FROM objects WHERE id = ?", [obj_id])
        flash("Objeto eliminado correctamente", "warning")
    except Exception as e:
        flash(f"Error al eliminar objeto: {e}", "danger")
        
    # Redirige a la página de reportes si viene de allí (o a la lista principal)
    # Una mejora posterior podría ser redirigir a request.referrer
    if request.referrer and 'reports' in request.referrer:
        return redirect(url_for("reports"))
    
    return redirect(url_for("list_objects"))


# ==========================
#       LISTAR / BUSCAR
# ==========================
@app.route("/objects")
def list_objects():
    if "user_id" not in session:
        return redirect(url_for("login"))

    q = request.args.get("q", "")

    if q:
        qlike = f"%{q}%"
        objects = query_db(
            "SELECT * FROM objects WHERE name LIKE ? OR description LIKE ? OR location LIKE ? ORDER BY date_found DESC",
            (qlike, qlike, qlike),
        )
    else:
        objects = query_db("SELECT * FROM objects ORDER BY date_found DESC") 

    return render_template("list_objects.html", objects=objects, q=q)


# ==========================
#       MARCAR COMO ENTREGADO
# ==========================
@app.route("/objects/<int:obj_id>/deliver", methods=["POST"])
def deliver_object(obj_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    owner = request.form.get("owner_name")

    try:
        execute_db(
            "UPDATE objects SET status = 'entregado', owner_name = ? WHERE id = ?",
            (owner, obj_id),
        )
        flash("Objeto marcado como entregado")
    except Exception as e:
        flash(f"Error al marcar como entregado: {e}", "danger")
        
    return redirect(url_for("list_objects"))

# ==========================
#       REPORTES 📊
# ==========================
@app.route("/reports")
def reports():
    if "user_id" not in session:
        return redirect(url_for("login"))

    total = query_db("SELECT COUNT(*) AS c FROM objects", one=True)["c"]
    entregados = query_db(
        "SELECT COUNT(*) AS c FROM objects WHERE status = 'entregado'",
        one=True,
    )["c"]
    encontrados = total - entregados

    # 🚨 ACTUALIZACIÓN CLAVE: Incluir 'id' para permitir la eliminación individual
    objetos_antiguos = query_db(
        """
        SELECT id, name, date_found 
        FROM objects 
        WHERE julianday(strftime('%Y-%m-%d', 'now')) - julianday(date_found) > 365
          AND status = 'encontrado'
        ORDER BY date_found ASC
        """
    )

    return render_template(
        "reports.html",
        total=total,
        entregados=entregados,
        encontrados=encontrados,
        objetos_antiguos=objetos_antiguos
    )


# ==========================
#       EJECUCIÓN
# ==========================
if __name__ == "__main__":
    app.run(debug=True)