# db_setup.py
import mysql.connector
from mysql.connector import Error

# --- Configuración de Conexión ---
# ¡Asegúrate de que estos valores coincidan con tu docker-compose.yml!
DB_HOST = "localhost" 
DB_USER = "astrox_user"      # <--- ¡CÁMBIALO!
DB_PASSWORD = "n0m3l01734" # <--- ¡CÁMBIALO!
DB_NAME = "astrox_data"

def get_db_connection():
    """Intenta establecer y devolver la conexión a la base de datos."""
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=3307 # El puerto que mapeaste en Docker
        )
        if connection.is_connected():
            return connection
    except Error as e:
        # Si hay un error, el mensaje te ayudará a diagnosticarlo
        print(f"❌ Error de conexión a MySQL: {e}")
        print("Verifica que las credenciales en db_setup.py sean correctas.")
        return None
    return None

def create_tables(connection):
    """Define y crea la tabla principal para los datos de asteroides (NEOs)."""
    # Aquí definimos la estructura (esquema) de la tabla 'neo_asteroids'
    create_neo_table_query = """
    CREATE TABLE IF NOT EXISTS neo_asteroids (
        id INT AUTO_INCREMENT PRIMARY KEY,
        neo_reference_id VARCHAR(20) UNIQUE,
        name VARCHAR(100) NOT NULL,
        is_hazardous BOOLEAN,
        max_diameter_km FLOAT,
        close_approach_date DATE,
        relative_velocity_kmps FLOAT
    );
    """
    try:
        cursor = connection.cursor()
        cursor.execute(create_neo_table_query)
        connection.commit() # Confirma los cambios en la base de datos
        print("✅ Tabla 'neo_asteroids' creada o ya existente.")
        cursor.close()
    except Error as e:
        print(f"❌ Error al crear la tabla: {e}")

if __name__ == "__main__":
    conn = get_db_connection()
    if conn:
        print("✅ Conexión a MySQL establecida.")
        create_tables(conn)
        conn.close()
        print("Conexión cerrada.")
    else:
        print("❌ No se pudo conectar a la base de datos. Verifica credenciales o Docker.")