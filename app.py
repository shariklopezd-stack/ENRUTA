

from flask import Flask, request
from database.conexion import obtener_conexion
from werkzeug.security import generate_password_hash
import sqlite3

app = Flask(__name__)

@app.route("/")
def inicio():
    return "Bienvenidos a EnRuta"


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


if __name__ == "__main__":
    app.run(debug=True)
