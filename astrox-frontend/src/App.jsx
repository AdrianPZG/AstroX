// src/App.jsx
import React, { useState, useEffect } from 'react';
import DataDashboard from './components/DataDashboard';
import AIPredictor from './components/AIPredictor';
import './App.css'; // Usaremos App.css para los estilos

const API_BASE_URL = 'http://127.0.0.1:8000';

function App() {
  const [neos, setNeos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const response = await fetch(`${API_BASE_URL}/neos`);
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        setNeos(data);
        setError(null);
      } catch (e) {
        console.error('Error fetching NEO data:', e);
        setError("Error al conectar con la API de FastAPI. Asegúrate de que el backend esté corriendo en http://127.0.0.1:8000.");
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  if (loading) return <h1>Cargando datos astronómicos...</h1>;
  if (error) return <h1 style={{color: '#ff6b6b'}}>{error}</h1>;

  return (
    <div className="AstroX-app">
      <header>
        <h1>AstroX 🚀</h1>
        <p>Análisis en tiempo real de Objetos Cercanos a la Tierra (NEOs) con IA</p>
      </header>

      <main>
        <AIPredictor />
        <DataDashboard neos={neos} />
      </main>

      <footer>
        <p>AstroX Project - Backend Python/FastAPI - Frontend React/Chart.js</p>
      </footer>
    </div>
  );
}

export default App;