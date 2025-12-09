import sqlite3
import os
import csv
from datetime import datetime
from modules.utils import BASE_DIR, REPORTS_DIR

DB_PATH = os.path.join(BASE_DIR, "database.db")

def create_connection():
    """Crea una conexión a la base de datos SQLite."""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
    return conn

def  create_tables():
    """Crea las tablas necesarias si no existen."""
    conn = create_connection()
    if conn:
        cursor = conn.cursor()
        
        # Tabla Usuarios
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT,
                image_count INTEGER DEFAULT 0
            )
        """)

        # Tabla Asistencia
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                date TEXT,
                time TEXT,
                confidence TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        conn.commit()
        conn.close()

def insert_user(user_id, name):
    """Inserta o actualiza un usuario."""
    conn = create_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Verificar si existe
    cursor.execute("SELECT id FROM users WHERE id=?", (user_id,))
    data = cursor.fetchone()
    
    if data:
        # Actualizar
        cursor.execute("UPDATE users SET name=?, created_at=? WHERE id=?", (name, now, user_id))
    else:
        # Insertar
        cursor.execute("INSERT INTO users (id, name, created_at) VALUES (?, ?, ?)", (user_id, name, now))
        
    conn.commit()
    conn.close()

def update_image_count(user_id, count):
    """Actualiza la cantidad de imágenes de un usuario."""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET image_count=? WHERE id=?", (count, user_id))
    conn.commit()
    conn.close()

def get_user_name(user_id):
    """Obtiene el nombre de un usuario por su ID."""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM users WHERE id=?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else "Desconocido"

def log_attendance(user_id, name, confidence):
    """Registra la asistencia."""
    conn = create_connection()
    cursor = conn.cursor()
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    
    # Evitar duplicados inmediatos (opcional: ej. mismo minuto)
    # Aquí implementamos inserción directa
    cursor.execute("INSERT INTO attendance (user_id, name, date, time, confidence) VALUES (?, ?, ?, ?, ?)",
                   (user_id, name, date_str, time_str, confidence))
    
    conn.commit()
    conn.close()

def get_last_attendance(limit=15):
    """Obtiene los últimos registros de asistencia."""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name, date, time, confidence FROM attendance ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def export_to_csv():
    """Exporta la tabla de asistencia a un archivo CSV."""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attendance")
    rows = cursor.fetchall()
    
    filename = f"attendance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(REPORTS_DIR, filename)
    
    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'User ID', 'Name', 'Date', 'Time', 'Confidence'])
            writer.writerows(rows)
        return filepath
    except Exception as e:
        print(f"Error exporting CSV: {e}")
        return None
    finally:
        conn.close()

def get_all_users():
    """Obtiene todos los usuarios registrados."""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, image_count FROM users")
    rows = cursor.fetchall()
    conn.close()
    return rows
