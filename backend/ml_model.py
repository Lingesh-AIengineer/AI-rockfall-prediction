import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'rockfall_model.pkl')

def generate_synthetic_data(num_samples=1000):
    """
    Generate synthetic data for rockfall prediction.
    Features:
    - slope_angle (degrees): 30 to 80
    - rainfall (mm): 0 to 200
    - vibration (mm/s): 0 to 50
    - rock_stability_index: 0 to 100 (higher is better)
    - drone_image_risk_score: 0 to 10 (higher is worse)
    
    Target:
    - risk_level: 'Low', 'Medium', 'High'
    """
    np.random.seed(42)
    
    slope_angle = np.random.uniform(30, 80, num_samples)
    rainfall = np.random.uniform(0, 200, num_samples)
    vibration = np.random.uniform(0, 50, num_samples)
    rock_stability_index = np.random.uniform(0, 100, num_samples)
    drone_image_risk_score = np.random.uniform(0, 10, num_samples)
    
    # Calculate a composite risk score
    # Higher risk: steep slope, high rainfall, high vibration, low stability, high drone score
    risk_score = (
        (slope_angle - 30) / 50 * 0.2 +
        (rainfall) / 200 * 0.25 +
        (vibration) / 50 * 0.2 +
        (100 - rock_stability_index) / 100 * 0.15 +
        (drone_image_risk_score) / 10 * 0.2
    )

    # Add some noise
    risk_score += np.random.normal(0, 0.05, num_samples)
    
    # Classify into Low, Medium, High
    conditions = [
        (risk_score < 0.45),
        (risk_score >= 0.45) & (risk_score < 0.70),
        (risk_score >= 0.70)
    ]
    choices = ['Low', 'Medium', 'High']
    # Explicitly set default='Unknown' to match the string dtype of choices array
    risk_level = np.select(conditions, choices, default='Unknown')
    
    df = pd.DataFrame({
        'slope_angle': slope_angle,
        'rainfall': rainfall,
        'vibration': vibration,
        'rock_stability': rock_stability_index,
        'drone_score': drone_image_risk_score,
        'risk_level': risk_level
    })
    
    return df

def train_model():
    print("Generating synthetic data...")
    df = generate_synthetic_data(2000)
    
    X = df[['slope_angle', 'rainfall', 'vibration', 'rock_stability', 'drone_score']]
    y = df['risk_level']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Random Forest Classifier...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    accuracy = model.score(X_test, y_test)
    print(f"Model trained. Accuracy on test set: {accuracy:.2f}")
    
    print(f"Saving model to {MODEL_PATH}...")
    joblib.dump(model, MODEL_PATH)
    print("Model saved successfully.")

def predict_risk(features):
    """
    features: List or dict with ['slope_angle', 'rainfall', 'vibration', 'rock_stability', 'drone_score']
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Run training first.")
        
    model = joblib.load(MODEL_PATH)
    
    # Prepare input
    if isinstance(features, dict):
        input_data = pd.DataFrame([features])
    else:
        input_data = pd.DataFrame([features], columns=['slope_angle', 'rainfall', 'vibration', 'rock_stability', 'drone_score'])
        
    prediction = model.predict(input_data)[0]
    
    # Get probabilities
    proba = model.predict_proba(input_data)[0]
    max_proba = max(proba)
    
    return prediction, float(max_proba)

if __name__ == '__main__':
    train_model()
