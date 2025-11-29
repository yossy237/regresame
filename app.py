from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
import database
from database import query_db, execute_db, close_connection

app = Flask(__name__)
app.secret_key = "clave_super_secreta"  # Cámbiala por una más segura
close_connection(app)


# ==========================
#       LOGIN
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
            return redirect(url_for("index"))

        flash("Usuario o contraseña incorrectos")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ==========================
#      PÁGINA PRINCIPAL
# ==========================
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return redirect(url_for("list_objects"))


# ==========================
#   REGISTRAR OBJETO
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

        execute_db(
            "INSERT INTO objects (name, description, location, date_found) VALUES (?, ?, ?, ?)",
            (name, description, location, date_found),
        )

        flash("Objeto registrado correctamente")
        return redirect(url_for("list_objects"))

    return render_template("register_object.html")


# ==========================
#     LISTAR / BUSCAR
# ==========================
@app.route("/objects")
def list_objects():
    if "user_id" not in session:
        return redirect(url_for("login"))

    q = request.args.get("q", "")

    if q:
        qlike = f"%{q}%"
        objects = query_db(
            "SELECT * FROM objects WHERE name LIKE ? OR description LIKE ? OR location LIKE ?",
            (qlike, qlike, qlike),
        )
    else:
        objects = query_db("SELECT * FROM objects")

    return render_template("list_objects.html", objects=objects, q=q)


# ==========================
#   MARCAR COMO ENTREGADO
# ==========================
@app.route("/objects/<int:obj_id>/deliver", methods=["POST"])
def deliver_object(obj_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    owner = request.form.get("owner_name")

    execute_db(
        "UPDATE objects SET status = 'entregado', owner_name = ? WHERE id = ?",
        (owner, obj_id),
    )

    flash("Objeto marcado como entregado")
    return redirect(url_for("list_objects"))


# ==========================
#         REPORTES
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

    return render_template(
        "reports.html",
        total=total,
        entregados=entregados,
        encontrados=encontrados,
    )


# ==========================
#        EJECUCIÓN
# ==========================
if __name__ == "__main__":
    app.run(debug=True)
