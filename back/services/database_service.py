import sqlite3
import os
from datetime import datetime


class DatabaseService:
    def __init__(self, db_path="data/bitacora.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bitacora (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_persona TEXT NOT NULL,
                nivel_riesgo TEXT NOT NULL,
                confianza REAL NOT NULL,
                fecha_hora TEXT NOT NULL,
                edad TEXT,
                personalidad TEXT,
                antecedentes TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"Base de datos inicializada: {self.db_path}")
    
    def registrar_deteccion(self, resultado):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Manejar datos de manera segura
            detalles = resultado.get('details', {})
            
            cursor.execute('''
                INSERT INTO bitacora
                (nombre_persona, nivel_riesgo, confianza, fecha_hora,
                edad, personalidad, antecedentes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                resultado.get('name', 'Desconocido'),
                resultado.get('risk', 'No evaluado'),
                resultado.get('confidence', 0),
                fecha_hora,
                detalles.get('age', ''),
                detalles.get('personality', ''),
                detalles.get('antecedents', '')
            ))
            
            conn.commit()
            conn.close()
            print(f"Registro guardado en "
                  f"bitácora: {resultado.get('name', 'Desconocido')} "
                  f"- {fecha_hora}")
            return True
            
        except Exception as e:
            print(f"Error guardando en bitácora: {e}")
            return False
    
    def obtener_bitacora(self, limite=100):
        """Obtiene los registros de la bitácora"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM bitacora 
                ORDER BY fecha_hora DESC 
                LIMIT ?
            ''', (limite,))
            
            registros = cursor.fetchall()
            conn.close()
            return registros
        except Exception as e:
            print(f"Error obteniendo bitácora: {e}")
            return []