from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import random
from datetime import datetime

# Import ML model
from ml_model import predict_risk

app = Flask(__name__)
CORS(app)  # Allow all domains for demo purposes

DB_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    user = conn.execute('SELECT id, username, role FROM users WHERE username = ? AND password = ?', 
                        (username, password)).fetchone()
    conn.close()
    
    if user:
        return jsonify({
            'status': 'success',
            'user': dict(user)
        })
    else:
        return jsonify({'status': 'error', 'message': 'Invalid credentials'}), 401

@app.route('/api/dashboard', methods=['GET'])
def dashboard_data():
    conn = get_db_connection()
    
    # Get recent alerts count
    alerts_count = conn.execute("SELECT COUNT(*) FROM alerts WHERE status = 'Unresolved'").fetchone()[0]
    
    # Get recent predictions
    recent_preds = conn.execute("SELECT * FROM predictions ORDER BY timestamp DESC LIMIT 5").fetchall()
    
    conn.close()
    
    # Simulate current overall risk level
    overall_risk = "Low"
    if alerts_count > 0:
        overall_risk = "High"
    elif random.random() > 0.8:
        overall_risk = "Medium"
        
    return jsonify({
        'overall_risk': overall_risk,
        'unresolved_alerts': alerts_count,
        'recent_predictions': [dict(p) for p in recent_preds],
        'weather': {
            'temperature': round(random.uniform(20.0, 35.0), 1),
            'humidity': round(random.uniform(40.0, 80.0), 1),
            'wind_speed': round(random.uniform(5.0, 25.0), 1)
        }
    })

@app.route('/api/sensors', methods=['GET'])
def get_sensors():
    # Simulate real-time sensor data
    sensors = [
        {'id': 'S-01', 'type': 'Vibration', 'value': round(random.uniform(0.5, 15.0), 2), 'unit': 'mm/s', 'status': 'Normal'},
        {'id': 'S-02', 'type': 'Slope Extensometer', 'value': round(random.uniform(0.0, 5.0), 2), 'unit': 'mm', 'status': 'Normal'},
        {'id': 'S-03', 'type': 'Rain Gauge', 'value': round(random.uniform(0.0, 50.0), 2), 'unit': 'mm/h', 'status': 'Normal'},
        {'id': 'S-04', 'type': 'Tiltmeter', 'value': round(random.uniform(0.1, 2.5), 2), 'unit': 'degrees', 'status': 'Warning' if random.random() > 0.8 else 'Normal'}
    ]
    
    # Randomly make a sensor show Danger/High value
    if random.random() > 0.9:
        sensors[0]['value'] = round(random.uniform(40.0, 60.0), 2)
        sensors[0]['status'] = 'Danger'
        
    return jsonify(sensors)

@app.route('/api/predict', methods=['POST'])
def predict():
    data = request.json
    
    try:
        # Extract features
        features = {
            'slope_angle': float(data['slope_angle']),
            'rainfall': float(data['rainfall']),
            'vibration': float(data['vibration']),
            'rock_stability': float(data['rock_stability']),
            'drone_score': float(data['drone_score'])
        }
        
        # Call ML model
        risk_level, probability = predict_risk(features)
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO predictions (slope_angle, rainfall, vibration, rock_stability, drone_score, risk_level, probability)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (features['slope_angle'], features['rainfall'], features['vibration'], 
              features['rock_stability'], features['drone_score'], risk_level, probability))
        
        # If High risk, create an alert
        if risk_level == 'High':
            msg = f"High rockfall risk predicted (Prob: {probability:.2f}). Triggered by manual prediction."
            conn.execute("INSERT INTO alerts (risk_level, message) VALUES (?, ?)", ('High', msg))
            
        conn.commit()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'risk_level': str(risk_level),
            'probability': float(probability)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    conn = get_db_connection()
    alerts = conn.execute("SELECT * FROM alerts ORDER BY timestamp DESC LIMIT 20").fetchall()
    conn.close()
    
    return jsonify([dict(a) for a in alerts])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
