# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db_setup import get_db_connection
from typing import List, Dict, Any

# Importamos las funciones de nuestro nuevo módulo de ML
from ml_model import load_model, predict_hazard 

# ----------------------------------------------------------------------
# 1. INICIALIZACIÓN DE FASTAPI Y MIDDLEWARE (Definición de 'app')
# ----------------------------------------------------------------------

# Inicialización de FastAPI
app = FastAPI(
    title="AstroX NEO API",
    description="API para obtener datos y predicciones de asteroides."
)

# Configuración de CORS (Permite la comunicación con el frontend de JavaScript)
origins = [
    "http://localhost",
    "http://127.0.0.1",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:3000", # Puerto común para desarrollo JS
]
app.add_middleware(
    CORSMiddleware,
    # Permite todos los orígenes para facilitar el desarrollo, luego lo restringiremos
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# ----------------------------------------------------------------------
# 2. CARGA DE RECURSOS (MODELO DE IA)
# ----------------------------------------------------------------------

# Cargar el modelo de IA al inicio de la aplicación
ASTEROID_MODEL = load_model()
if ASTEROID_MODEL is None:
    print("❗ Advertencia: Modelo de IA no cargado. Ejecuta ml_model.py primero para entrenar y guardar el modelo.")


# ----------------------------------------------------------------------
# 3. ENDPOINTS (RUTAS)
# ----------------------------------------------------------------------

# Endpoint 1: Bienvenida
@app.get("/")
def read_root():
    """Endpoint de bienvenida."""
    return {"message": "Bienvenido a la API de AstroX. Visita /docs para ver la documentación."}

# Endpoint 2: Obtener todos los NEOs de la DB
@app.get("/neos", response_model=List[Dict[str, Any]])
def get_all_neos():
    """Obtiene una lista de todos los asteroides almacenados en la base de datos."""

    conn = get_db_connection()
    if conn is None:
        # Devolver error si no se puede conectar a la DB
        return {"error": "No se pudo conectar a la base de datos"}, 500

    try:
        cursor = conn.cursor(dictionary=True) 
        # Traemos todos los datos insertados, ordenados por fecha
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

# Endpoint 3: Predicción de IA
@app.get("/predict")
def predict_hazard_route(diameter: float, velocity: float):
    """
    Realiza una predicción de riesgo (True/False) para un asteroide 
    basada en su diámetro y velocidad usando el modelo de ML.
    """

    if ASTEROID_MODEL is None:
        return {"error": "El modelo de IA no está disponible en el servidor."}, 503

    try:
        # Ejecutamos la predicción con el modelo cargado
        is_hazardous_prediction = predict_hazard(
            ASTEROID_MODEL, 
            diameter, 
            velocity
        )

        return {
            "diameter_km": diameter,
            "velocity_kmps": velocity,
            "is_hazardous_predicted": is_hazardous_prediction,
            "info": "Predicción de riesgo basada en el modelo entrenado."
        }
    except Exception as e:
        return {"error": f"Error al procesar la predicción: {e}"}, 500