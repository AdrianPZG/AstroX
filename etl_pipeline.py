# etl_pipeline.py
import requests
from datetime import date, timedelta
from mysql.connector import Error

# Reutilizamos la función de conexión de tu script de setup
from db_setup import get_db_connection 

# --- Configuración de API ---
NASA_API_KEY = "DEMO_KEY" 
NEOWS_URL = "https://api.nasa.gov/neo/rest/v1/feed"

def fetch_neo_data():
    """
    [E]xtrae datos de la API de la NASA para los Objetos Cercanos a la Tierra (NEOs).
    """
    hoy = date.today()
    fecha_inicio = (hoy - timedelta(days=3)).strftime('%Y-%m-%d')
    fecha_fin = hoy.strftime('%Y-%m-%d')
    
    params = {
        "start_date": fecha_inicio,
        "end_date": fecha_fin,
        "api_key": NASA_API_KEY
    }
    
    print(f"Buscando datos NEO desde {fecha_inicio} hasta {fecha_fin}...")
    
    try:
        response = requests.get(NEOWS_URL, params=params)
        response.raise_for_status() 
        print("✅ Datos obtenidos correctamente de la API.")
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error al obtener datos de la API: {e}")
        return None

def transform_data(raw_data):
    """
    [T]ransforma los datos JSON complejos de la API en una lista de tuplas
    que se alinean con el esquema de tu tabla 'neo_asteroids'.
    """
    asteroids_data = []
    
    if not raw_data or 'near_earth_objects' not in raw_data:
        return asteroids_data

    for date_str, neo_list in raw_data['near_earth_objects'].items():
        for neo in neo_list:
            
            # Extracción de valores clave
            ref_id = neo['neo_reference_id']
            name = neo['name']
            is_hazardous = neo['is_potentially_hazardous_asteroid']
            max_diameter = neo['estimated_diameter']['kilometers']['estimated_diameter_max']
            
            # Datos de acercamiento
            if neo['close_approach_data']:
                approach = neo['close_approach_data'][0]
                approach_date = approach['close_approach_date']
                velocity_kmps = float(approach['relative_velocity']['kilometers_per_second'])
            else:
                approach_date = None
                velocity_kmps = None

            # Creación de la tupla (el orden debe coincidir con la tabla)
            asteroid_tuple = (
                ref_id, name, is_hazardous, max_diameter, 
                approach_date, velocity_kmps
            )
            asteroids_data.append(asteroid_tuple)
            
    return asteroids_data

def load_data(data_to_load, connection):
    """
    [L]o carga la lista de tuplas en la base de datos MySQL, actualizando duplicados.
    """
    sql = """
    INSERT INTO neo_asteroids (
        neo_reference_id, name, is_hazardous, max_diameter_km, 
        close_approach_date, relative_velocity_kmps
    ) VALUES (%s, %s, %s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE 
        name=VALUES(name),
        is_hazardous=VALUES(is_hazardous),
        max_diameter_km=VALUES(max_diameter_km);
    """
    
    try:
        cursor = connection.cursor()
        cursor.executemany(sql, data_to_load)
        connection.commit()
        print(f"✅ Se insertaron/actualizaron {cursor.rowcount} registros en la base de datos.")
    except Error as e:
        print(f"❌ Error al cargar datos: {e}")
        connection.rollback() 

# --- PUNTOS DE ENTRADA DEL PROGRAMA ---
if __name__ == "__main__":
    print("Iniciando Pipeline ETL para AstroX...")
    
    # 1. Extracción (E)
    raw_data = fetch_neo_data()
    
    if raw_data:
        # 2. Transformación (T)
        processed_data = transform_data(raw_data)
        print(f"Total de asteroides listos para cargar: {len(processed_data)}")
        
        # 3. Carga (L)
        conn = get_db_connection()
        if conn:
            load_data(processed_data, conn)
            conn.close()
            print("Pipeline ETL completado y conexión a DB cerrada.")