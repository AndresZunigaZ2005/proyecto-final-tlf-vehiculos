# storage.py
import sqlite3
from models import Vehicle, Owner
import json
from typing import Optional

DB_FILE = 'vehiculos.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS vehicles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        placa TEXT UNIQUE,
        vin TEXT UNIQUE,
        marca TEXT,
        modelo TEXT,
        anio INTEGER,
        color TEXT,
        tipo TEXT,
        numero_motor TEXT,
        propietario TEXT -- JSON
    )
    ''')
    conn.commit()
    conn.close()

def save_vehicle(v: Vehicle) -> bool:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    try:
        cur.execute('''
        INSERT INTO vehicles (placa, vin, marca, modelo, anio, color, tipo, numero_motor, propietario)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            v.placa, v.vin, v.marca, v.modelo, v.anio, v.color, v.tipo, v.numero_motor,
            json.dumps(v.propietario.__dict__)
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError as e:
        print("Error al guardar:", e)
        return False
    finally:
        conn.close()

def list_vehicles():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute('SELECT id, placa, vin, marca, modelo, anio, color, tipo, numero_motor, propietario FROM vehicles')
    rows = cur.fetchall()
    conn.close()
    results = []
    for r in rows:
        owner = json.loads(r[9])
        results.append({
            'id': r[0],
            'placa': r[1],
            'vin': r[2],
            'marca': r[3],
            'modelo': r[4],
            'anio': r[5],
            'color': r[6],
            'tipo': r[7],
            'numero_motor': r[8],
            'propietario': owner
        })
    return results
