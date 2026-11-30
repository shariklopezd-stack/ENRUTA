
from flask import Flask
from database.conexion import obtener_conexion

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

if __name__ == "__main__":
    app.run(debug=True)