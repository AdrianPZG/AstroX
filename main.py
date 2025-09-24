# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Reutilizamos la conexión de la DB
from db_setup import get_db_connection 
from typing import List, Dict, Any

# 1. Inicialización de FastAPI
app = FastAPI(
    title="AstroX NEO API",
    description="API para obtener datos de asteroides desde MySQL."
)

# 2. Configuración de CORS
# Esto es VITAL: permite que tu frontend (JS) acceda a esta API.
origins = [
    "http://localhost",
    "http://127.0.0.1",
    # Permitimos cualquier puerto temporal para desarrollo
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:3000", # Puertos comunes para desarrollo JS
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Por ahora, permitimos todos los orígenes para no complicarnos.
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# 3. Endpoints (Rutas) de la API

@app.get("/")
def read_root():
    """Endpoint de bienvenida."""
    return {"message": "Bienvenido a la API de AstroX. Visita /docs para ver la documentación."}

@app.get("/neos", response_model=List[Dict[str, Any]])
def get_all_neos():
    """Obtiene una lista de todos los asteroides almacenados en la base de datos."""

    conn = get_db_connection()
    if conn is None:
        # Si hay error de conexión a DB, devolvemos un error 500
        return {"error": "No se pudo conectar a la base de datos"}, 500

    try:
        cursor = conn.cursor(dictionary=True) # Retorna los resultados como diccionarios
        # Traemos todos los datos insertados
        cursor.execute("SELECT * FROM neo_asteroids ORDER BY close_approach_date DESC;")
        neos = cursor.fetchall()
        return neos

    except Exception as e:
        print(f"Error al obtener datos: {e}")
        return {"error": f"Error del servidor: {e}"}, 500

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()