import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'vulnvision.db')

def inicializar_db():
    print("[*] Configurando base de datos local...")
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS escaneos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            objetivo TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS servicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            escaneo_id INTEGER,
            ip TEXT,
            puerto INTEGER,
            protocolo TEXT,
            estado TEXT,
            servicio TEXT,
            version TEXT,
            FOREIGN KEY(escaneo_id) REFERENCES escaneos(id)
        )
    ''')
    
    conexion.commit()
    conexion.close()
    print(f"[+] Base de datos inicializada con éxito en: {DB_PATH}")

def guardar_escaneo(objetivo):
    """Registra el escaneo y devuelve su ID para relacionarlo con los servicios"""
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    cursor.execute("INSERT INTO escaneos (objetivo) VALUES (?)", (objetivo,))
    escaneo_id = cursor.lastrowid
    conexion.commit()
    conexion.close()
    return escaneo_id

def guardar_servicios(escaneo_id, datos_host):
    """Guarda todos los puertos y servicios asociados al ID del escaneo"""
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()
    ip = datos_host['ip']
    
    for srv in datos_host['servicios']:
        cursor.execute('''
            INSERT INTO servicios (escaneo_id, ip, puerto, protocolo, estado, servicio, version)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (escaneo_id, ip, srv['puerto'], srv['protocolo'], srv['estado'], srv['servicio'], srv['version']))
        
    conexion.commit()
    conexion.close()

if __name__ == "__main__":
    inicializar_db()