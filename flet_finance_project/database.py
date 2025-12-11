import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "sample_data.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    # Tables: categorias, transacciones, alertas, presupuestos
    cur.executescript(""" 
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS categorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS presupuestos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categoria_id INTEGER NOT NULL,
        monto REAL NOT NULL,
        periodo_inicio TEXT NOT NULL,
        periodo_fin TEXT NOT NULL,
        FOREIGN KEY(categoria_id) REFERENCES categorias(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS transacciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT NOT NULL CHECK(tipo IN ('INGRESO','GASTO')),
        monto REAL NOT NULL,
        fecha TEXT NOT NULL,
        descripcion TEXT,
        categoria_id INTEGER,
        fuente TEXT,
        FOREIGN KEY(categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS alertas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categoria_id INTEGER,
        mensaje TEXT NOT NULL,
        creado_en TEXT NOT NULL,
        leido INTEGER DEFAULT 0,
        FOREIGN KEY(categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
    );

    CREATE INDEX IF NOT EXISTS idx_trans_fecha ON transacciones(fecha);
    CREATE INDEX IF NOT EXISTS idx_trans_monto ON transacciones(monto);
    CREATE INDEX IF NOT EXISTS idx_trans_categoria ON transacciones(categoria_id);
    """)
    conn.commit()
    conn.close()

def seed_sample_data():
    conn = get_connection()
    cur = conn.cursor()
    # Insert default categories if empty
    cur.execute("SELECT count(*) as c FROM categorias")
    if cur.fetchone()["c"] == 0:
        categorias = ['Alimentación','Transporte','Entretenimiento','Salario','Freelance','Inversiones']
        for c in categorias:
            cur.execute("INSERT INTO categorias (nombre) VALUES (?)",(c,))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    seed_sample_data()
