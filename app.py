from flask import Flask, render_template, request, redirect
import sqlite3

# Crear la aplicación
app = Flask(__name__)


# Conectar con la base de datos
def conectar_bd():
    conexion = sqlite3.connect("enruta.db")
    conexion.row_factory = sqlite3.Row
    return conexion


# Crear la tabla de domiciliarios
def crear_tabla():

    conexion = conectar_bd()

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS domiciliarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL
        )
    """)

    conexion.commit()
    conexion.close()


# Página principal
@app.route("/")
def inicio():

    conexion = conectar_bd()

    domiciliarios = conexion.execute(
        "SELECT * FROM domiciliarios"
    ).fetchall()

    conexion.close()

    return render_template(
        "domiciliarios.html",
        domiciliarios=domiciliarios
    )


# Registrar domiciliario
@app.route("/registrar", methods=["POST"])
def registrar():

    nombre = request.form["nombre"]
    telefono = request.form["telefono"]

    conexion = conectar_bd()

    conexion.execute(
        "INSERT INTO domiciliarios (nombre, telefono) VALUES (?, ?)",
        (nombre, telefono)
    )

    conexion.commit()
    conexion.close()

    return redirect("/")


# Iniciar aplicación
if __name__ == "__main__":

    crear_tabla()

    app.run(debug=True)