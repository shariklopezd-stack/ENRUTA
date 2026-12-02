from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

# Crear aplicación
app = Flask(__name__)

app.secret_key = "enruta_desarrollo_2026"

# Ruta de la base de datos
RUTA_DB = Path(__file__).resolve().parent / "enruta.db"


# CONEXIÓN A LA BASE DE DATOS
def conectar_bd():

    conexion = sqlite3.connect(RUTA_DB)

    conexion.row_factory = sqlite3.Row

    return conexion


# CREAR TABLAS NECESARIAS
def crear_tablas():

    conexion = conectar_bd()

    # Tabla de domiciliarios
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS domiciliarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            disponibilidad TEXT DEFAULT 'Disponible'
        )
    """)

    # Verificar columnas
    columnas = conexion.execute(
        "PRAGMA table_info(domiciliarios)"
    ).fetchall()

    nombres = [columna["name"] for columna in columnas]

    if "disponibilidad" not in nombres:

        conexion.execute("""
            ALTER TABLE domiciliarios
            ADD COLUMN disponibilidad TEXT DEFAULT 'Disponible'
        """)

    # TABLA TEMPORAL PARA PRUEBAS DE ENTREGAS
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS entregas_prueba (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            cliente TEXT NOT NULL,

            direccion TEXT NOT NULL,

            telefono TEXT NOT NULL,

            domiciliario_id INTEGER,

            fecha TEXT NOT NULL,

            estado TEXT DEFAULT 'Pendiente',

            FOREIGN KEY (domiciliario_id)
            REFERENCES domiciliarios(id)
        )
    """)

    conexion.commit()

    conexion.close()


# ==========================================
# MÓDULO DE DOMICILIARIOS
# ==========================================

# CONSULTAR DOMICILIARIOS
@app.route("/")
def inicio():

    conexion = conectar_bd()

    domiciliarios = conexion.execute("""
        SELECT * FROM domiciliarios
        ORDER BY id DESC
    """).fetchall()

    conexion.close()

    return render_template(
        "domiciliarios.html",
        domiciliarios=domiciliarios
    )


# REGISTRAR DOMICILIARIO
@app.route("/registrar", methods=["POST"])
def registrar():

    nombre = request.form.get("nombre", "").strip()

    telefono = request.form.get("telefono", "").strip()

    if not nombre or not telefono:

        flash("Todos los campos son obligatorios.", "error")

        return redirect(url_for("inicio"))

    conexion = conectar_bd()

    conexion.execute("""
        INSERT INTO domiciliarios (nombre, telefono)
        VALUES (?, ?)
    """, (nombre, telefono))

    conexion.commit()

    conexion.close()

    flash("Domiciliario registrado correctamente.", "exito")

    return redirect(url_for("inicio"))


# EDITAR DOMICILIARIO
@app.route("/editar/<int:id>", methods=["POST"])
def editar(id):

    nombre = request.form.get("nombre", "").strip()

    telefono = request.form.get("telefono", "").strip()

    disponibilidad = request.form.get("disponibilidad")

    if not nombre or not telefono:

        flash("Debes completar todos los campos.", "error")

        return redirect(url_for("inicio"))

    if disponibilidad not in ["Disponible", "No disponible"]:

        flash("Estado de disponibilidad no válido.", "error")

        return redirect(url_for("inicio"))

    conexion = conectar_bd()

    conexion.execute("""
        UPDATE domiciliarios

        SET nombre = ?,
            telefono = ?,
            disponibilidad = ?

        WHERE id = ?

    """, (nombre, telefono, disponibilidad, id))

    conexion.commit()

    conexion.close()

    flash("Información del domiciliario actualizada.", "exito")

    return redirect(url_for("inicio"))


# ELIMINAR DOMICILIARIO
@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):

    conexion = conectar_bd()

    conexion.execute("""
        DELETE FROM domiciliarios
        WHERE id = ?
    """, (id,))

    conexion.commit()

    conexion.close()

    flash("Domiciliario eliminado correctamente.", "exito")

    return redirect(url_for("inicio"))


# ==========================================
# MÓDULO DE ENTREGAS
# ==========================================

# CONSULTAR Y MOSTRAR ENTREGAS
@app.route("/entregas")
def consultar_entregas():

    conexion = conectar_bd()

    entregas = conexion.execute("""
        SELECT
            e.id,
            e.cliente,
            e.direccion,
            e.telefono,
            e.fecha,
            e.estado,
            d.nombre AS domiciliario

        FROM entregas_prueba e

        LEFT JOIN domiciliarios d
        ON e.domiciliario_id = d.id

        ORDER BY e.id DESC

    """).fetchall()

    domiciliarios = conexion.execute("""
        SELECT * FROM domiciliarios
        ORDER BY nombre
    """).fetchall()

    conexion.close()

    return render_template(
        "entregas.html",
        entregas=entregas,
        domiciliarios=domiciliarios
    )


# REGISTRAR ENTREGA
@app.route("/registrar-entrega", methods=["POST"])
def registrar_entrega():

    cliente = request.form.get("cliente", "").strip()

    direccion = request.form.get("direccion", "").strip()

    telefono = request.form.get("telefono", "").strip()

    domiciliario_id = request.form.get("domiciliario_id")

    fecha = request.form.get("fecha")

    if not all([cliente, direccion, telefono, domiciliario_id, fecha]):

        flash("Debes completar todos los campos.", "error")

        return redirect(url_for("consultar_entregas"))

    try:

        domiciliario_id = int(domiciliario_id)

    except ValueError:

        flash("Selecciona un domiciliario válido.", "error")

        return redirect(url_for("consultar_entregas"))

    conexion = conectar_bd()

    domiciliario = conexion.execute("""
        SELECT id
        FROM domiciliarios
        WHERE id = ?
        AND disponibilidad = 'Disponible'
    """, (domiciliario_id,)).fetchone()

    if not domiciliario:

        conexion.close()

        flash("El domiciliario seleccionado no está disponible.", "error")

        return redirect(url_for("consultar_entregas"))

    conexion.execute("""
        INSERT INTO entregas_prueba
        (
            cliente,
            direccion,
            telefono,
            domiciliario_id,
            fecha
        )

        VALUES (?, ?, ?, ?, ?)

    """, (cliente, direccion, telefono, domiciliario_id, fecha))

    conexion.commit()

    conexion.close()

    flash("Entrega registrada correctamente.", "exito")

    return redirect(url_for("consultar_entregas"))


# ACTUALIZAR ESTADO DE ENTREGA
@app.route("/actualizar-entrega/<int:id>", methods=["POST"])
def actualizar_entrega(id):

    estado = request.form.get("estado")

    estados_validos = [
        "Pendiente",
        "En camino",
        "Entregada"
    ]

    if estado not in estados_validos:

        flash("Estado de entrega no válido.", "error")

        return redirect(url_for("consultar_entregas"))

    conexion = conectar_bd()

    conexion.execute("""
        UPDATE entregas_prueba

        SET estado = ?

        WHERE id = ?

    """, (estado, id))

    conexion.commit()

    conexion.close()

    flash("Estado de entrega actualizado.", "exito")

    return redirect(url_for("consultar_entregas"))


# ELIMINAR ENTREGA
@app.route("/eliminar-entrega/<int:id>", methods=["POST"])
def eliminar_entrega(id):

    conexion = conectar_bd()

    conexion.execute("""
        DELETE FROM entregas_prueba
        WHERE id = ?
    """, (id,))

    conexion.commit()

    conexion.close()

    flash("Entrega eliminada correctamente.", "exito")

    return redirect(url_for("consultar_entregas"))


# INICIAR APLICACIÓN
if __name__ == "__main__":

    crear_tablas()

    app.run(debug=True)