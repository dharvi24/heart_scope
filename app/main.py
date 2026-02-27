from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import pickle
from fastapi.middleware.cors import CORSMiddleware
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(BASE_DIR, "app/model/best_cardio_model_v2.pkl")
columns_path = os.path.join(BASE_DIR, "app/model/model_columns.pkl")

app = FastAPI(title="Cardio Disease Predictor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Temporary for deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the new model (a Pipeline containing the scaler and RandomForest)
with open(model_path, "rb") as f:
    model = pickle.load(f)

# Load column names to ensure consistency
with open(columns_path, "rb") as f:
    model_columns = pickle.load(f)

class PatientData(BaseModel):
    age: int          # in days
    gender: int       # 1 for women, 2 for men
    height: float
    weight: float
    ap_hi: int
    ap_lo: int
    cholesterol: int
    gluc: int
    smoke: int
    alco: int
    active: int

@app.get("/")
def root():
    return {"message": "Cardio Prediction API Running with Optimized Model"}

@app.post("/predict")
def predict(data: PatientData):
    # Convert input to DataFrame for processing
    input_dict = data.model_dump()
    df = pd.DataFrame([input_dict])

    # 1. Feature Engineering (must match training script)
    df['age_years'] = (df['age'] / 365).astype(int)
    df['BMI'] = df['weight'] / ((df['height'] / 100) ** 2)
    # Map gender (1: women, 2: men -> 0, 1)
    df['gender'] = df['gender'].map({1: 0, 2: 1})
    
    # 2. Select columns in the correct order
    df_model = df[model_columns]

    # 3. Prediction
    # Since 'model' is a Pipeline, it scales the data automatically!
    probabilities = model.predict_proba(df_model)
    risk_percentage = round(probabilities[0][1] * 100, 2)

    # 4. Risk classification
    if risk_percentage < 30:
        risk_level = "Low Risk"
        heart_status = "Healthy heart"
    elif risk_percentage < 70:
        risk_level = "Moderate Risk"
        heart_status = "Needs attention"
    else:
        risk_level = "High Risk"
        heart_status = "Immediate medical attention advised"

    return {
        "risk": risk_level,
        "risk_level": risk_level,
        "risk_percentage": risk_percentage,
        "heart_life_status": heart_status
    }

