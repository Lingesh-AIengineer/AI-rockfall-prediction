document.addEventListener('DOMContentLoaded', () => {
    // Only run on dashboard page
    if (!document.getElementById('riskTrendChart')) return;
    
    // Set current date
    document.getElementById('currentDate').textContent = new Date().toLocaleDateString('en-US', { 
        weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' 
    });
    
    // Chart instance
    let trendChart;
    
    // Initialize chart
    function initChart() {
        const ctx = document.getElementById('riskTrendChart').getContext('2d');
        
        // Gradient for line chart
        const gradient = ctx.createLinearGradient(0, 0, 0, 400);
        gradient.addColorStop(0, 'rgba(248, 81, 73, 0.5)'); // Danger red
        gradient.addColorStop(1, 'rgba(88, 166, 255, 0.1)'); // Blue
        
        trendChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['12am', '4am', '8am', '12pm', '4pm', '8pm', 'Now'],
                datasets: [{
                    label: 'Calculated Risk Probability (%)',
                    data: [12, 15, 22, 18, 35, 42, 0], // Sample data, last point updated live
                    borderColor: '#f85149',
                    backgroundColor: gradient,
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#fff',
                    pointBorderColor: '#f85149',
                    pointRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#8b949e' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#8b949e' }
                    }
                }
            }
        });
    }
    
    // Load dashboard data
    async function loadDashboardData() {
        try {
            const data = await fetchAPI('/dashboard');
            
            // Update KPIs
            const riskEl = document.getElementById('riskLevel');
            riskEl.textContent = data.overall_risk;
            riskEl.className = 'value ' + (data.overall_risk === 'High' ? 'text-danger' : 
                                         (data.overall_risk === 'Medium' ? 'text-warning' : 'text-success'));
            
            document.getElementById('alertCount').textContent = data.unresolved_alerts;
            document.getElementById('alertCount').className = 'value ' + (data.unresolved_alerts > 0 ? 'text-danger' : 'text-success');
            
            document.getElementById('weatherTemp').textContent = `${data.weather.temperature} °C`;
            document.getElementById('vibIndex').textContent = "Normal"; // Would be dynamic
            
            // Handle Danger Banner
            const dangerBanner = document.getElementById('dangerBanner');
            if (data.overall_risk === 'High') {
                dangerBanner.style.display = 'flex';
            } else {
                dangerBanner.style.display = 'none';
            }
            
            // Update Recent Predictions UI
            const listEl = document.getElementById('recentPredictionsList');
            if (data.recent_predictions && data.recent_predictions.length > 0) {
                listEl.innerHTML = '';
                data.recent_predictions.forEach(p => {
                    const probPercent = (p.probability * 100).toFixed(1);
                    const item = document.createElement('div');
                    item.className = 'alert-item';
                    item.innerHTML = `
                        <div>
                            <div style="font-size: 0.9rem; margin-bottom: 5px;">Prob: <strong class="${getBadgeClass(p.risk_level).replace('badge-', 'text-')}">${probPercent}%</strong></div>
                            <div class="text-muted" style="font-size: 0.8rem;">${formatDate(p.timestamp)}</div>
                        </div>
                        <span class="${getBadgeClass(p.risk_level)}">${p.risk_level}</span>
                    `;
                    listEl.appendChild(item);
                });
                
                // Update chart last value if we have a recent prediction
                if (trendChart && data.recent_predictions.length > 0) {
                    const latestProb = data.recent_predictions[0].probability * 100;
                    trendChart.data.datasets[0].data[6] = latestProb;
                    trendChart.update();
                }
            } else {
                listEl.innerHTML = '<p class="text-muted">No recent predictions found.</p>';
            }
            
        } catch (error) {
            console.error('Failed to load dashboard:', error);
        }
    }
    
    // Initialize
    initChart();
    loadDashboardData();
    
    // Refresh data every 30 seconds
    setInterval(loadDashboardData, 30000);
});
