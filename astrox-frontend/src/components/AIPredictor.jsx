// src/components/AIPredictor.jsx
import React, { useState } from 'react';

const API_BASE_URL = 'http://127.0.0.1:8000';

const AIPredictor = () => {
    const [diameter, setDiameter] = useState(0.5);
    const [velocity, setVelocity] = useState(40);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setResult(null);

        try {
            const response = await fetch(`${API_BASE_URL}/predict?diameter=${diameter}&velocity=${velocity}`);
            const data = await response.json();

            if (data.error) {
                setResult({ message: `Error en el modelo: ${data.error}`, isHazardous: false, error: true });
            } else {
                setResult({
                    message: data.is_hazardous_predicted ? 'PREDICCIÓN: ¡Potencialmente PELIGROSO! (Alto Riesgo)' : 'PREDICCIÓN: Bajo Riesgo (No peligroso)',
                    isHazardous: data.is_hazardous_predicted,
                    error: false
                });
            }
        } catch (error) {
            setResult({ message: 'Error de conexión con la API de IA.', isHazardous: false, error: true });
            console.error('Error al llamar a /predict:', error);
        } finally {
            setLoading(false);
        }
    };

    const getResultStyle = () => {
        if (!result) return {};
        if (result.error) return { backgroundColor: '#ff9800' };
        return { backgroundColor: result.isHazardous ? '#ff6b6b' : '#63d471' };
    };

    return (
        <div className="card">
            <h2>Predicción de Riesgo por IA</h2>
            <form onSubmit={handleSubmit}>
                <label>Diámetro Máx. (km):</label>
                <input type="number" step="0.01" value={diameter} onChange={(e) => setDiameter(e.target.value)} required />
                
                <label>Velocidad Relativa (km/s):</label>
                <input type="number" step="0.01" value={velocity} onChange={(e) => setVelocity(e.target.value)} required />
                
                <button type="submit" disabled={loading}>
                    {loading ? 'Prediciendo...' : 'Predecir Riesgo'}
                </button>
            </form>
            
            {result && (
                <div className="prediction-result" style={getResultStyle()}>
                    {result.message}
                </div>
            )}
        </div>
    );
};

export default AIPredictor;