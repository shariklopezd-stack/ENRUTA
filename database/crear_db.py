
import sqlite3
from pathlib import Path

# Ubicación de la base de datos
CARPETA = Path(__file__).resolve().parent
RUTA_DB = CARPETA / "enruta.db"

# Conectar con SQLite
conexion = sqlite3.connect(RUTA_DB)

# Crear tabla de empresas
conexion.execute("""
    CREATE TABLE IF NOT EXISTS empresas (
        id_empresa INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_negocio TEXT NOT NULL,
        correo TEXT NOT NULL COLLATE NOCASE UNIQUE,
        direccion TEXT NOT NULL,
        contrasena_hash TEXT NOT NULL,
        fecha_registro TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
""")

conexion.commit()
conexion.close()

print("Base de datos y tabla de empresas creadas correctamente.")
