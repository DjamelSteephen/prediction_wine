// Modèles simulés (dans un vrai projet, vous feriez des appels API)
// Pour Netlify, vous pouvez utiliser un backend serverless ou simuler avec des règles

async function predictQuality() {
    const wineType = document.getElementById('red').checked ? 'red' : 'white';
    
    // Récupérer les valeurs
    const features = {
        fixed_acidity: parseFloat(document.getElementById('fixed_acidity').value),
        volatile_acidity: parseFloat(document.getElementById('volatile_acidity').value),
        citric_acid: parseFloat(document.getElementById('citric_acid').value),
        residual_sugar: parseFloat(document.getElementById('residual_sugar').value),
        chlorides: parseFloat(document.getElementById('chlorides').value),
        free_sulfur_dioxide: parseFloat(document.getElementById('free_sulfur_dioxide').value),
        total_sulfur_dioxide: parseFloat(document.getElementById('total_sulfur_dioxide').value),
        density: parseFloat(document.getElementById('density').value),
        ph: parseFloat(document.getElementById('ph').value),
        sulphates: parseFloat(document.getElementById('sulphates').value),
        alcohol: parseFloat(document.getElementById('alcohol').value)
    };
    
    // Simuler une prédiction (à remplacer par un vrai appel API)
    const probability = simulatePrediction(features, wineType);
    const prediction = probability > 0.5 ? 1 : 0;
    
    displayResult(prediction, probability);
}

function simulatePrediction(features, wineType) {
    // Algorithme simple de prédiction basé sur des règles métier
    let score = 0;
    
    // Alcool
    if (features.alcohol > 11) score += 0.3;
    else if (features.alcohol > 9.5) score += 0.15;
    
    // pH
    if (features.ph >= 3.0 && features.ph <= 3.6) score += 0.2;
    
    // Acidité volatile
    if (features.volatile_acidity < 0.5) score += 0.2;
    else if (features.volatile_acidity < 0.7) score += 0.1;
    
    // Sulfates
    if (features.sulphates > 0.6) score += 0.15;
    
    // Densité
    if (features.density < 0.998) score += 0.15;
    
    return Math.min(0.95, Math.max(0.05, score));
}

function displayResult(prediction, probability) {
    const resultCard = document.getElementById('resultCard');
    const resultContent = document.getElementById('resultContent');
    const resultDiv = document.getElementById('resultContent');
    
    resultCard.style.display = 'block';
    
    const quality = prediction === 1 ? '🍷 BON VIN' : '❌ MAUVAIS VIN';
    const qualityClass = prediction === 1 ? 'result-good' : 'result-bad';
    
    resultDiv.innerHTML = `
        <div class="${qualityClass} fade-in">
            <h2>${quality}</h2>
            <p class="mt-3">Probabilité d'être un bon vin: <strong>${(probability * 100).toFixed(1)}%</strong></p>
            <div class="probability-bar" style="width: ${probability * 100}%"></div>
            <p>Niveau de confiance: ${prediction === 1 ? (probability * 100).toFixed(1) : ((1-probability) * 100).toFixed(1)}%</p>
        </div>
    `;
    
    // Créer le graphique
    const ctx = document.getElementById('gaugeChart').getContext('2d');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [probability * 100, 100 - (probability * 100)],
                backgroundColor: ['#4ecdc4', '#e0e0e0'],
                borderWidth: 0
            }]
        },
        options: {
            cutout: '70%',
            plugins: {
                tooltip: { enabled: false },
                legend: { display: false }
            }
        }
    });
}

async function predictCSV() {
    const file = document.getElementById('csvFile').files[0];
    const wineType = document.getElementById('csvWineType').value;
    
    if (!file) {
        alert('Veuillez sélectionner un fichier CSV');
        return;
    }
    
    Papa.parse(file, {
        header: true,
        dynamicTyping: true,
        complete: function(results) {
            const data = results.data;
            const predictions = data.map(row => {
                const probability = simulatePrediction(row, wineType);
                return {
                    ...row,
                    prediction: probability > 0.5 ? 'Bon 🍷' : 'Mauvais ❌',
                    probability: probability
                };
            });
            
            displayCSVResults(predictions);
        }
    });
}

function displayCSVResults(predictions) {
    const resultsDiv = document.getElementById('csvResults');
    const goodCount = predictions.filter(p => p.prediction === 'Bon 🍷').length;
    const avgProb = predictions.reduce((sum, p) => sum + p.probability, 0) / predictions.length;
    
    resultsDiv.innerHTML = `
        <div class="alert alert-success">
            <h5>📊 Résultats</h5>
            <p>Vins de bonne qualité: ${goodCount}/${predictions.length}</p>
            <p>Probabilité moyenne: ${(avgProb * 100).toFixed(1)}%</p>
        </div>
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr><th>Prédiction</th><th>Probabilité</th><th>Alcool</th><th>pH</th></tr>
                </thead>
                <tbody>
                    ${predictions.map(p => `
                        <tr>
                            <td>${p.prediction}</td>
                            <td>${(p.probability * 100).toFixed(1)}%</td>
                            <td>${p.alcohol}</td>
                            <td>${p.ph}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

// Initialisation de la comparaison
window.onload = function() {
    // Vin rouge
    const redFeatures = {
        alcohol: 9.4, ph: 3.51, volatile_acidity: 0.7, sulphates: 0.56, density: 0.9978
    };
    const redProb = simulatePrediction(redFeatures, 'red');
    
    // Vin blanc
    const whiteFeatures = {
        alcohol: 8.8, ph: 3.00, volatile_acidity: 0.27, sulphates: 0.45, density: 1.0010
    };
    const whiteProb = simulatePrediction(whiteFeatures, 'white');
    
    document.getElementById('redCompareResult').innerHTML = `
        <div class="text-center">
            <h3>${redProb > 0.5 ? '🍷 Bon Vin' : '❌ Mauvais Vin'}</h3>
            <p>Probabilité: ${(redProb * 100).toFixed(1)}%</p>
        </div>
    `;
    
    document.getElementById('whiteCompareResult').innerHTML = `
        <div class="text-center">
            <h3>${whiteProb > 0.5 ? '🍷 Bon Vin' : '❌ Mauvais Vin'}</h3>
            <p>Probabilité: ${(whiteProb * 100).toFixed(1)}%</p>
        </div>
    `;
    
    // Graphique comparatif
    const ctx = document.getElementById('compareChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Vin Rouge', 'Vin Blanc'],
            datasets: [{
                label: 'Probabilité de bonne qualité (%)',
                data: [redProb * 100, whiteProb * 100],
                backgroundColor: ['#dc3545', '#6c757d']
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
};