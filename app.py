import os
import sqlite3
from datetime import datetime
from flask import Flask, flash, g, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "enruta-clave-secreta-local"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "enruta.db")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            correo TEXT
        );

        CREATE TABLE IF NOT EXISTS servicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT,
            precio REAL NOT NULL CHECK (precio > 0),
            disponible INTEGER NOT NULL DEFAULT 1,
            estado TEXT NOT NULL DEFAULT 'Activo'
        );

        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            total REAL NOT NULL CHECK (total >= 0),
            estado TEXT NOT NULL DEFAULT 'Confirmado',
            fecha TEXT NOT NULL,
            FOREIGN KEY (cliente_id) REFERENCES clientes (id)
        );

        CREATE TABLE IF NOT EXISTS detalle_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            servicio_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL CHECK (cantidad > 0),
            precio_unitario REAL NOT NULL CHECK (precio_unitario > 0),
            subtotal REAL NOT NULL CHECK (subtotal >= 0),
            FOREIGN KEY (pedido_id) REFERENCES pedidos (id) ON DELETE CASCADE,
            FOREIGN KEY (servicio_id) REFERENCES servicios (id)
        );
        """
    )

    count = db.execute("SELECT COUNT(*) AS total FROM clientes").fetchone()[0]
    if count == 0:
        db.executemany(
            "INSERT INTO clientes (nombre, telefono, correo) VALUES (?, ?, ?)",
            [
                ("Valentina Restrepo", "3104567890", "valentina@correo.com"),
                ("Mateo Gómez", "3157891234", "mateo@correo.com"),
                ("Camila Ortiz", "3209876543", "camila@correo.com"),
            ],
        )
    db.commit()
    db.close()


@app.route("/")
def inicio():
    return redirect(url_for("gestionar_servicios"))


@app.route("/servicios", methods=["GET", "POST"])
def gestionar_servicios():
    db = get_db()

    if request.method == "POST":
        nombre = (request.form.get("nombre") or "").strip()
        categoria = (request.form.get("categoria") or "").strip()
        precio_raw = (request.form.get("precio") or "").strip()
        disponible = 1 if request.form.get("disponible") else 0

        if not nombre:
            flash("El nombre del servicio es obligatorio.", "error")
            return redirect(url_for("gestionar_servicios"))

        try:
            precio = float(precio_raw)
            if precio <= 0:
                raise ValueError()
        except ValueError:
            flash("Ingresa un precio unitario válido mayor que 0.", "error")
            return redirect(url_for("gestionar_servicios"))

        db.execute(
            """
            INSERT INTO servicios (nombre, categoria, precio, disponible, estado)
            VALUES (?, ?, ?, ?, 'Activo')
            """,
            (nombre, categoria, precio, disponible),
        )
        db.commit()
        flash("Servicio registrado correctamente.", "ok")
        return redirect(url_for("gestionar_servicios"))

    filtro_estado = (request.args.get("estado") or "todos").strip()
    if filtro_estado == "activos":
        servicios = db.execute(
            "SELECT * FROM servicios WHERE estado = 'Activo' ORDER BY id DESC"
        ).fetchall()
    elif filtro_estado == "cancelados":
        servicios = db.execute(
            "SELECT * FROM servicios WHERE estado = 'Cancelado' ORDER BY id DESC"
        ).fetchall()
    else:
        filtro_estado = "todos"
        servicios = db.execute("SELECT * FROM servicios ORDER BY id DESC").fetchall()

    servicio_editar = None
    editar_id = request.args.get("editar")
    if editar_id and editar_id.isdigit():
        servicio_editar = db.execute(
            "SELECT * FROM servicios WHERE id = ?", (int(editar_id),)
        ).fetchone()

    return render_template(
        "servicios.html",
        servicios=servicios,
        servicio_editar=servicio_editar,
        filtro_estado=filtro_estado,
    )


@app.route("/servicios/editar/<int:servicio_id>", methods=["POST"])
def editar_servicio(servicio_id):
    db = get_db()
    servicio = db.execute(
        "SELECT * FROM servicios WHERE id = ?", (servicio_id,)
    ).fetchone()

    if not servicio:
        flash("El servicio no existe.", "error")
        return redirect(url_for("gestionar_servicios"))

    nombre = (request.form.get("nombre") or "").strip()
    categoria = (request.form.get("categoria") or "").strip()
    precio_raw = (request.form.get("precio") or "").strip()
    disponible = 1 if request.form.get("disponible") else 0

    if not nombre:
        flash("El nombre del servicio es obligatorio.", "error")
        return redirect(url_for("gestionar_servicios", editar=servicio_id))

    try:
        precio = float(precio_raw)
        if precio <= 0:
            raise ValueError()
    except ValueError:
        flash("Ingresa un precio válido mayor que 0.", "error")
        return redirect(url_for("gestionar_servicios", editar=servicio_id))

    db.execute(
        """
        UPDATE servicios
        SET nombre = ?, categoria = ?, precio = ?, disponible = ?
        WHERE id = ?
        """,
        (nombre, categoria, precio, disponible, servicio_id),
    )
    db.commit()
    flash("Servicio actualizado correctamente.", "ok")
    return redirect(url_for("gestionar_servicios"))


@app.route("/servicios/cancelar/<int:servicio_id>", methods=["POST"])
def cancelar_servicio(servicio_id):
    db = get_db()
    servicio = db.execute(
        "SELECT * FROM servicios WHERE id = ?", (servicio_id,)
    ).fetchone()

    if not servicio:
        flash("El servicio no existe.", "error")
        return redirect(url_for("gestionar_servicios"))

    db.execute(
        """
        UPDATE servicios
        SET estado = 'Cancelado', disponible = 0
        WHERE id = ?
        """,
        (servicio_id,),
    )
    db.commit()
    flash("Registro de servicio cancelado.", "ok")
    return redirect(url_for("gestionar_servicios"))


@app.route("/pedidos", methods=["GET", "POST"])
def gestionar_pedidos():
    db = get_db()

    if request.method == "POST":
        cliente_id_raw = request.form.get("cliente_id") or ""
        servicio_ids = request.form.getlist("servicio_id[]")
        cantidades = request.form.getlist("cantidad[]")

        if not cliente_id_raw.isdigit():
            flash("Selecciona un cliente válido.", "error")
            return redirect(url_for("gestionar_pedidos"))

        cliente_id = int(cliente_id_raw)
        cliente = db.execute(
            "SELECT id FROM clientes WHERE id = ?", (cliente_id,)
        ).fetchone()
        if not cliente:
            flash("El cliente seleccionado no existe.", "error")
            return redirect(url_for("gestionar_pedidos"))

        items_validos = []
        total_pedido = 0.0

        for s_id_raw, cant_raw in zip(servicio_ids, cantidades):
            if not s_id_raw:
                continue
            if not s_id_raw.isdigit():
                flash("Uno de los servicios seleccionados no es válido.", "error")
                return redirect(url_for("gestionar_pedidos"))

            try:
                cant = int(cant_raw)
                if cant <= 0:
                    raise ValueError()
            except ValueError:
                flash("La cantidad de cada servicio debe ser mayor que 0.", "error")
                return redirect(url_for("gestionar_pedidos"))

            servicio = db.execute(
                """
                SELECT id, precio
                FROM servicios
                WHERE id = ? AND disponible = 1 AND estado = 'Activo'
                """,
                (int(s_id_raw),),
            ).fetchone()

            if not servicio:
                flash("Hay un servicio no disponible o cancelado en el pedido.", "error")
                return redirect(url_for("gestionar_pedidos"))

            precio_unit = float(servicio["precio"])
            subtotal = precio_unit * cant
            total_pedido += subtotal
            items_validos.append((servicio["id"], cant, precio_unit, subtotal))

        if not items_validos:
            flash("Debes agregar al menos un servicio al pedido.", "error")
            return redirect(url_for("gestionar_pedidos"))

        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M")
        cursor = db.execute(
            """
            INSERT INTO pedidos (cliente_id, total, estado, fecha)
            VALUES (?, ?, 'Confirmado', ?)
            """,
            (cliente_id, total_pedido, fecha_actual),
        )
        pedido_id = cursor.lastrowid

        for s_id, cant, precio_unit, subtotal in items_validos:
            db.execute(
                """
                INSERT INTO detalle_pedido (pedido_id, servicio_id, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
                """,
                (pedido_id, s_id, cant, precio_unit, subtotal),
            )

        db.commit()
        flash("Pedido guardado correctamente.", "ok")
        return redirect(url_for("gestionar_pedidos"))

    clientes = db.execute("SELECT * FROM clientes ORDER BY nombre ASC").fetchall()
    servicios = db.execute(
        """
        SELECT * FROM servicios
        WHERE disponible = 1 AND estado = 'Activo'
        ORDER BY nombre ASC
        """
    ).fetchall()
    pedidos = db.execute(
        """
        SELECT p.id, c.nombre AS cliente_nombre, p.total, p.estado, p.fecha
        FROM pedidos p
        JOIN clientes c ON p.cliente_id = c.id
        ORDER BY p.id DESC
        """
    ).fetchall()

    return render_template(
        "pedidos.html",
        clientes=clientes,
        servicios=servicios,
        pedidos=pedidos,
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)