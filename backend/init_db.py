from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "dev_sistema_erp.db"


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_keys = ON;")

        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre VARCHAR(100) NOT NULL UNIQUE,
                activo BOOLEAN NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS impuestos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo_sri VARCHAR(10) NOT NULL UNIQUE,
                descripcion VARCHAR(100) NOT NULL,
                porcentaje NUMERIC(5, 2) NOT NULL
            );

            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                categoria_id INTEGER NOT NULL REFERENCES categorias(id),
                impuesto_id INTEGER NOT NULL REFERENCES impuestos(id),
                codigo_barras VARCHAR(50) UNIQUE,
                nombre VARCHAR(150) NOT NULL,
                precio_venta NUMERIC(12, 2) NOT NULL,
                stock_actual NUMERIC(12, 4) NOT NULL DEFAULT 0,
                stock_minimo NUMERIC(12, 4) NOT NULL DEFAULT 0,
                activo BOOLEAN NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS historial_precios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL REFERENCES productos(id),
                precio_venta NUMERIC(12, 2) NOT NULL,
                fecha_inicio TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                fecha_fin TEXT,
                motivo VARCHAR(200)
            );
            """
        )

        impuestos_sri = [
            ("0", "IVA 0%", 0.00),
            ("4", "IVA 15%", 15.00),
            ("6", "No Objeto de Impuesto", 0.00),
            ("7", "Exento de IVA", 0.00),
        ]

        for codigo, desc, pct in impuestos_sri:
            cur.execute(
                "INSERT OR IGNORE INTO impuestos (codigo_sri, descripcion, porcentaje) VALUES (?, ?, ?)",
                (codigo, desc, pct),
            )

        conn.commit()
        print("Tablas e impuestos SRI creados en SQLite.")
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
