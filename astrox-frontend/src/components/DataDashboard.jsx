// src/components/DataDashboard.jsx
import React from 'react';
import { Pie, Bar } from 'react-chartjs-2';
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js';

// Registrar los elementos de Chart.js que vamos a usar
ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

const DataDashboard = ({ neos }) => {
    if (neos.length === 0) return <p>No hay datos de asteroides para mostrar.</p>;

    // -----------------------------------------------------------
    // Lógica para Gráfica de Peligrosidad (Pie Chart)
    // -----------------------------------------------------------
    const hazardCount = neos.reduce((acc, neo) => {
        neo.is_hazardous ? acc.hazardous++ : acc.safe++;
        return acc;
    }, { hazardous: 0, safe: 0 });

    const pieData = {
        labels: ['Potencialmente Peligrosos', 'No Peligrosos'],
        datasets: [{
            data: [hazardCount.hazardous, hazardCount.safe],
            backgroundColor: ['#ff6b6b', '#63d471'],
        }]
    };

    // -----------------------------------------------------------
    // Lógica para Gráfica de Velocidad Promedio (Bar Chart)
    // -----------------------------------------------------------
    const hazardousVelocities = neos.filter(n => n.is_hazardous).map(n => n.relative_velocity_kmps).filter(v => v !== null);
    const safeVelocities = neos.filter(n => !n.is_hazardous).map(n => n.relative_velocity_kmps).filter(v => v !== null);

    const avgHazardous = hazardousVelocities.length ? (hazardousVelocities.reduce((a, b) => a + b) / hazardousVelocities.length).toFixed(2) : 0;
    const avgSafe = safeVelocities.length ? (safeVelocities.reduce((a, b) => a + b) / safeVelocities.length).toFixed(2) : 0;

    const barData = {
        labels: ['Peligrosos', 'No Peligrosos'],
        datasets: [{
            label: 'Velocidad Promedio (km/s)',
            data: [avgHazardous, avgSafe],
            backgroundColor: ['#ff6b6b', '#5aa9e6'],
        }]
    };

    return (
        <section id="data-section">
            <h2>Visualización de Datos Históricos</h2>
            <div className="charts-container">
                <div className="chart-box card">
                    <h3>NEOs Potencialmente Peligrosos</h3>
                    <Pie data={pieData} options={{ responsive: true, maintainAspectRatio: false }} />
                </div>
                <div className="chart-box card">
                    <h3>Velocidad Promedio por Peligrosidad</h3>
                    <Bar data={barData} options={{ responsive: true, maintainAspectRatio: false, scales: { y: { beginAtZero: true } } }} />
                </div>
            </div>

            <div className="card">
                <h2>Tabla de Últimos NEOs</h2>
                <table id="neos-table">
                    <thead>
                        <tr>
                            <th>Nombre</th>
                            <th>Diámetro Máx. (km)</th>
                            <th>Velocidad (km/s)</th>
                            <th>Peligroso (NASA)</th>
                        </tr>
                    </thead>
                    <tbody>
                        {/* Tomamos solo los 10 NEOs más recientes para la tabla */}
                        {neos.slice(0, 10).map(neo => (
                            <tr key={neo.neo_reference_id}>
                                <td>{neo.name}</td>
                                <td>{parseFloat(neo.max_diameter_km).toFixed(3)}</td>
                                <td>{parseFloat(neo.relative_velocity_kmps).toFixed(2)}</td>
                                <td className={neo.is_hazardous ? 'hazardous' : 'safe'}>
                                    {neo.is_hazardous ? 'Sí' : 'No'}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </section>
    );
};

export default DataDashboard;