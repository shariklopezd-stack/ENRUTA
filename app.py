
from flask import Flask, request, render_template
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user, current_user
)
from werkzeug.security import (
    generate_password_hash, check_password_hash
)
from database.conexion import obtener_conexion
import sqlite3

app = Flask(__name__)

# Configuración de sesiones
app.config["SECRET_KEY"] = "clave-desarrollo-enruta-2026"

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.unauthorized_handler
def no_autorizado():
    return {"error": "Debes iniciar sesión para acceder"}, 401


# Representación de una empresa
class Empresa(UserMixin):

    def __init__(self, id_empresa, nombre_negocio, correo, contrasena_hash):
        self.id = id_empresa
        self.nombre_negocio = nombre_negocio
        self.correo = correo
        self.contrasena_hash = contrasena_hash


# Buscar una empresa cuando Flask-Login necesita recuperar la sesión
@login_manager.user_loader
def cargar_empresa(id_empresa):

    conexion = obtener_conexion()

    fila = conexion.execute(
        "SELECT * FROM empresas WHERE id_empresa = ?",
        (id_empresa,)
    ).fetchone()

    conexion.close()

    if fila:
        return Empresa(
            fila["id_empresa"],
            fila["nombre_negocio"],
            fila["correo"],
            fila["contrasena_hash"]
        )

    return None


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/probar-db")
def probar_db():

    conexion = obtener_conexion()

    resultado = conexion.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    conexion.close()

    tablas = [fila["name"] for fila in resultado]

    return {
        "mensaje": "Conexión exitosa",
        "tablas": tablas
    }


@app.route("/registro", methods=["POST"])
def registrar_empresa():

    nombre = request.form.get("nombre_negocio")
    correo = request.form.get("correo")
    direccion = request.form.get("direccion")
    contrasena = request.form.get("contrasena")

    if not all([nombre, correo, direccion, contrasena]):
        return {"error": "Todos los campos son obligatorios"}, 400

    contrasena_hash = generate_password_hash(contrasena)

    conexion = obtener_conexion()

    try:
        conexion.execute("""
            INSERT INTO empresas
            (nombre_negocio, correo, direccion, contrasena_hash)
            VALUES (?, ?, ?, ?)
        """, (nombre, correo, direccion, contrasena_hash))

        conexion.commit()

        return {"mensaje": "Empresa registrada correctamente"}, 201

    except sqlite3.IntegrityError:
        return {"error": "Este correo ya está registrado"}, 409

    finally:
        conexion.close()


# Inicio de sesión
@app.route("/iniciar-sesion", methods=["POST"])
def iniciar_sesion():

    correo = request.form.get("correo")
    contrasena = request.form.get("contrasena")

    if not correo or not contrasena:
        return {"error": "Debes ingresar correo y contraseña"}, 400

    conexion = obtener_conexion()

    empresa = conexion.execute(
        "SELECT * FROM empresas WHERE correo = ?",
        (correo,)
    ).fetchone()

    conexion.close()

    if empresa and check_password_hash(
        empresa["contrasena_hash"], contrasena
    ):

        usuario = Empresa(
            empresa["id_empresa"],
            empresa["nombre_negocio"],
            empresa["correo"],
            empresa["contrasena_hash"]
        )

        login_user(usuario)

        return {
            "mensaje": "Inicio de sesión exitoso",
            "negocio": usuario.nombre_negocio
        }, 200

    return {"error": "Correo o contraseña incorrectos"}, 401

@app.route("/empresas", methods=["GET"])
@login_required
def consultar_empresas():

    conexion = obtener_conexion()

    empresas = conexion.execute("""
        SELECT id_empresa, nombre_negocio, correo, direccion, fecha_registro
        FROM empresas
    """).fetchall()

    conexion.close()

    return {
        "empresas": [dict(empresa) for empresa in empresas]
    }

@app.route("/editar-empresa", methods=["PUT"])
@login_required
def editar_empresa():

    nombre = request.form.get("nombre_negocio")
    correo = request.form.get("correo")
    direccion = request.form.get("direccion")

    if not all([nombre, correo, direccion]):
        return {"error": "Todos los campos son obligatorios"}, 400

    conexion = obtener_conexion()

    try:
        conexion.execute("""
            UPDATE empresas
            SET nombre_negocio = ?, correo = ?, direccion = ?
            WHERE id_empresa = ?
        """, (nombre, correo, direccion, current_user.id))

        conexion.commit()

        return {"mensaje": "Datos actualizados correctamente"}

    except sqlite3.IntegrityError:
        return {"error": "Ese correo ya está registrado"}, 409

    finally:
        conexion.close()

# Ruta privada de prueba
@app.route("/mi-cuenta")
@login_required
def mi_cuenta():

    return {
        "mensaje": "Sesión activa",
        "negocio": current_user.nombre_negocio,
        "correo": current_user.correo
    }


# Cerrar sesión
@app.route("/cerrar-sesion", methods=["POST"])
@login_required
def cerrar_sesion():

    logout_user()

    return {"mensaje": "Sesión cerrada correctamente"}


if __name__ == "__main__":
    app.run(debug=True)
