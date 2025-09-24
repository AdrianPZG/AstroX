# ml_model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib 

# Importamos la conexión a la base de datos
from db_setup import get_db_connection

# Ruta donde se guardará el modelo entrenado
MODEL_PATH = 'asteroid_hazard_model.joblib'

def fetch_data_for_ml(conn):
    """Obtiene los datos de la base de datos necesarios para entrenar el modelo."""
    sql = """
    SELECT max_diameter_km, relative_velocity_kmps, is_hazardous 
    FROM neo_asteroids 
    WHERE max_diameter_km IS NOT NULL AND relative_velocity_kmps IS NOT NULL;
    """
    try:
        # Pandas lee directamente el resultado de la consulta SQL
        df = pd.read_sql(sql, conn)
        print(f"Datos cargados para ML. Filas disponibles: {len(df)}")
        return df
    except Exception as e:
        print(f"Error al leer datos para ML: {e}")
        return pd.DataFrame() 

def train_and_save_model(df):
    """Entrena un modelo de clasificación (Regresión Logística) y lo guarda."""

    if df.empty or len(df) < 5: 
         print("❌ Advertencia: No hay suficientes datos para entrenar el modelo. Necesitas más de 5 filas.")
         return False

    # X (Features): Las variables que usamos para predecir (Diámetro y Velocidad)
    X = df[['max_diameter_km', 'relative_velocity_kmps']]
    # y (Target): Lo que queremos predecir (Si es peligroso)
    y = df['is_hazardous'] 

    # Dividir los datos: 80% para entrenamiento, 20% para prueba.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Entrenamiento del Modelo
    print("Iniciando entrenamiento del modelo...")
    model = LogisticRegression(solver='liblinear', random_state=0)
    model.fit(X_train, y_train)
    print("✅ Entrenamiento completado.")

    # Evaluación simple para verificar la calidad
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Precisión del modelo en el conjunto de prueba: {accuracy:.2f}")

    # Guardar el modelo en disco (usando joblib)
    joblib.dump(model, MODEL_PATH)
    print(f"✅ Modelo guardado en {MODEL_PATH}")
    return True

def load_model():
    """Carga el modelo entrenado desde el archivo .joblib."""
    try:
        return joblib.load(MODEL_PATH)
    except FileNotFoundError:
        print(f"❌ Modelo no encontrado en {MODEL_PATH}. Necesitas entrenarlo primero.")
        return None

def predict_hazard(model, diameter, velocity):
    """Realiza una predicción para un asteroide dado su diámetro y velocidad."""
    # Scikit-learn espera datos en formato de array 2D
    new_data = np.array([[diameter, velocity]]) 
    prediction = model.predict(new_data)
    # Retorna el resultado booleano
    return bool(prediction[0])

if __name__ == "__main__":
    conn = get_db_connection()
    if conn:
        data_df = fetch_data_for_ml(conn)
        if not data_df.empty:
            train_and_save_model(data_df)
        conn.close()