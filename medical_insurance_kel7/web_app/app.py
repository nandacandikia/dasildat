import os
import joblib
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# Paths to search for models
SEARCH_PATHS = [
    os.path.join(os.path.dirname(__file__), '..', 'models'),
    os.path.join(os.path.dirname(__file__), '..'),
    os.path.dirname(__file__)
]

def find_file(filename):
    """Search for a file in multiple directories."""
    for path in SEARCH_PATHS:
        full_path = os.path.join(path, filename)
        if os.path.exists(full_path):
            return full_path
    return None

def load_model_and_scaler(model_name):
    """Load model and scaler dynamically based on model name."""
    if model_name == 'nn':
        model_path = find_file('neural_network_insurance_model.pkl')
        scaler_path = find_file('neural_network_scaler.pkl')
        if model_path and scaler_path:
            return joblib.load(model_path), joblib.load(scaler_path)
    elif model_name == 'svr':
        model_path = find_file('svr_insurance_model.pkl')
        scaler_path = find_file('svr_scaler.pkl')
        if model_path and scaler_path:
            return joblib.load(model_path), joblib.load(scaler_path)
    elif model_name == 'dt':
        model_path = find_file('decision_tree_insurance_model.pkl')
        if model_path:
            return joblib.load(model_path), None
    return None, None

@app.route('/')
def home():
    available_models = {
        'nn': find_file('neural_network_insurance_model.pkl') is not None,
        'svr': find_file('svr_insurance_model.pkl') is not None,
        'dt': find_file('decision_tree_insurance_model.pkl') is not None
    }
    return render_template('index.html', models=available_models)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        model_choice = data.get('model', 'nn')
        
        # Load the selected model and scaler
        model, scaler = load_model_and_scaler(model_choice)
        if model is None:
            return jsonify({
                'error': f'Model "{model_choice.upper()}" is not trained or model files are missing on the server.'
            }), 404
            
        # Parse inputs
        age = float(data.get('age'))
        gender_str = data.get('gender')
        bmi = float(data.get('bmi'))
        children = int(data.get('children'))
        smoker_str = data.get('smoker')
        region = data.get('region')
        occupation = data.get('occupation')
        annual_income = float(data.get('annual_income_usd'))
        exercise_level = data.get('exercise_level')
        chronic_diseases = int(data.get('chronic_diseases'))
        doctor_visits = int(data.get('doctor_visits_per_year'))
        hospitalizations = int(data.get('hospitalizations_last_year'))
        alcohol = int(data.get('alcohol_consumption_per_week'))
        insurance_plan = data.get('insurance_plan')
        
        # Mapping binary values
        gender = 1 if gender_str == 'Male' else 0
        smoker = 1 if smoker_str == 'Yes' else 0
        
        if model_choice == 'dt':
            # 29 Features (drop_first=True)
            features_dict = {
                'age': age, 'gender': gender, 'bmi': bmi, 'children': children, 'smoker': smoker,
                'annual_income_usd': annual_income, 'chronic_diseases': chronic_diseases,
                'doctor_visits_per_year': doctor_visits, 'hospitalizations_last_year': hospitalizations,
                'alcohol_consumption_per_week': alcohol,
                'region_Northeast': 1 if region == 'Northeast' else 0,
                'region_Northwest': 1 if region == 'Northwest' else 0,
                'region_Southeast': 1 if region == 'Southeast' else 0,
                'region_Southwest': 1 if region == 'Southwest' else 0,
                'occupation_Doctor': 1 if occupation == 'Doctor' else 0,
                'occupation_Driver': 1 if occupation == 'Driver' else 0,
                'occupation_Engineer': 1 if occupation == 'Engineer' else 0,
                'occupation_Lawyer': 1 if occupation == 'Lawyer' else 0,
                'occupation_Manager': 1 if occupation == 'Manager' else 0,
                'occupation_Nurse': 1 if occupation == 'Nurse' else 0,
                'occupation_Office Worker': 1 if occupation == 'Office Worker' else 0,
                'occupation_Retail Worker': 1 if occupation == 'Retail Worker' else 0,
                'occupation_Teacher': 1 if occupation == 'Teacher' else 0,
                'occupation_Technician': 1 if occupation == 'Technician' else 0,
                'exercise_level_Low': 1 if exercise_level == 'Low' else 0,
                'exercise_level_Moderate': 1 if exercise_level == 'Moderate' else 0,
                'insurance_plan_Gold': 1 if insurance_plan == 'Gold' else 0,
                'insurance_plan_Premium': 1 if insurance_plan == 'Premium' else 0,
                'insurance_plan_Standard': 1 if insurance_plan == 'Standard' else 0
            }
            dt_cols = [
                'age', 'gender', 'bmi', 'children', 'smoker', 'annual_income_usd',
                'chronic_diseases', 'doctor_visits_per_year', 'hospitalizations_last_year', 'alcohol_consumption_per_week',
                'region_Northeast', 'region_Northwest', 'region_Southeast', 'region_Southwest',
                'occupation_Doctor', 'occupation_Driver', 'occupation_Engineer', 'occupation_Lawyer',
                'occupation_Manager', 'occupation_Nurse', 'occupation_Office Worker', 'occupation_Retail Worker',
                'occupation_Teacher', 'occupation_Technician',
                'exercise_level_Low', 'exercise_level_Moderate',
                'insurance_plan_Gold', 'insurance_plan_Premium', 'insurance_plan_Standard'
            ]
            features_df = pd.DataFrame([features_dict])[dt_cols]
            prediction = model.predict(features_df)[0]
            
        elif model_choice == 'svr':
            # 31 Features (drop_first=True + 2 Interaction features)
            smoker_bmi = smoker * bmi
            age_smoker = age * smoker
            
            features_dict = {
                'age': age, 'gender': gender, 'bmi': bmi, 'children': children, 'smoker': smoker,
                'annual_income_usd': annual_income, 'chronic_diseases': chronic_diseases,
                'doctor_visits_per_year': doctor_visits, 'hospitalizations_last_year': hospitalizations,
                'alcohol_consumption_per_week': alcohol,
                'smoker_bmi': smoker_bmi, 'age_smoker': age_smoker,
                'region_Northeast': 1 if region == 'Northeast' else 0,
                'region_Northwest': 1 if region == 'Northwest' else 0,
                'region_Southeast': 1 if region == 'Southeast' else 0,
                'region_Southwest': 1 if region == 'Southwest' else 0,
                'occupation_Doctor': 1 if occupation == 'Doctor' else 0,
                'occupation_Driver': 1 if occupation == 'Driver' else 0,
                'occupation_Engineer': 1 if occupation == 'Engineer' else 0,
                'occupation_Lawyer': 1 if occupation == 'Lawyer' else 0,
                'occupation_Manager': 1 if occupation == 'Manager' else 0,
                'occupation_Nurse': 1 if occupation == 'Nurse' else 0,
                'occupation_Office Worker': 1 if occupation == 'Office Worker' else 0,
                'occupation_Retail Worker': 1 if occupation == 'Retail Worker' else 0,
                'occupation_Teacher': 1 if occupation == 'Teacher' else 0,
                'occupation_Technician': 1 if occupation == 'Technician' else 0,
                'exercise_level_Low': 1 if exercise_level == 'Low' else 0,
                'exercise_level_Moderate': 1 if exercise_level == 'Moderate' else 0,
                'insurance_plan_Gold': 1 if insurance_plan == 'Gold' else 0,
                'insurance_plan_Premium': 1 if insurance_plan == 'Premium' else 0,
                'insurance_plan_Standard': 1 if insurance_plan == 'Standard' else 0
            }
            svr_cols = [
                'age', 'gender', 'bmi', 'children', 'smoker', 'annual_income_usd',
                'chronic_diseases', 'doctor_visits_per_year', 'hospitalizations_last_year', 'alcohol_consumption_per_week',
                'smoker_bmi', 'age_smoker',
                'region_Northeast', 'region_Northwest', 'region_Southeast', 'region_Southwest',
                'occupation_Doctor', 'occupation_Driver', 'occupation_Engineer', 'occupation_Lawyer',
                'occupation_Manager', 'occupation_Nurse', 'occupation_Office Worker', 'occupation_Retail Worker',
                'occupation_Teacher', 'occupation_Technician',
                'exercise_level_Low', 'exercise_level_Moderate',
                'insurance_plan_Gold', 'insurance_plan_Premium', 'insurance_plan_Standard'
            ]
            features_df = pd.DataFrame([features_dict])[svr_cols]
            features_scaled = scaler.transform(features_df)
            prediction = model.predict(features_scaled)[0]
            
        elif model_choice == 'nn':
            # 33 Features (drop_first=False)
            features_dict = {
                'age': age, 'gender': gender, 'bmi': bmi, 'children': children, 'smoker': smoker,
                'annual_income_usd': annual_income, 'chronic_diseases': chronic_diseases,
                'doctor_visits_per_year': doctor_visits, 'hospitalizations_last_year': hospitalizations,
                'alcohol_consumption_per_week': alcohol,
                'region_Central': 1 if region == 'Central' else 0,
                'region_Northeast': 1 if region == 'Northeast' else 0,
                'region_Northwest': 1 if region == 'Northwest' else 0,
                'region_Southeast': 1 if region == 'Southeast' else 0,
                'region_Southwest': 1 if region == 'Southwest' else 0,
                'occupation_Construction Worker': 1 if occupation == 'Construction Worker' else 0,
                'occupation_Doctor': 1 if occupation == 'Doctor' else 0,
                'occupation_Driver': 1 if occupation == 'Driver' else 0,
                'occupation_Engineer': 1 if occupation == 'Engineer' else 0,
                'occupation_Lawyer': 1 if occupation == 'Lawyer' else 0,
                'occupation_Manager': 1 if occupation == 'Manager' else 0,
                'occupation_Nurse': 1 if occupation == 'Nurse' else 0,
                'occupation_Office Worker': 1 if occupation == 'Office Worker' else 0,
                'occupation_Retail Worker': 1 if occupation == 'Retail Worker' else 0,
                'occupation_Teacher': 1 if occupation == 'Teacher' else 0,
                'occupation_Technician': 1 if occupation == 'Technician' else 0,
                'exercise_level_High': 1 if exercise_level == 'High' else 0,
                'exercise_level_Low': 1 if exercise_level == 'Low' else 0,
                'exercise_level_Moderate': 1 if exercise_level == 'Moderate' else 0,
                'insurance_plan_Basic': 1 if insurance_plan == 'Basic' else 0,
                'insurance_plan_Gold': 1 if insurance_plan == 'Gold' else 0,
                'insurance_plan_Premium': 1 if insurance_plan == 'Premium' else 0,
                'insurance_plan_Standard': 1 if insurance_plan == 'Standard' else 0
            }
            nn_cols = [
                'age', 'gender', 'bmi', 'children', 'smoker', 'annual_income_usd', 'chronic_diseases',
                'doctor_visits_per_year', 'hospitalizations_last_year', 'alcohol_consumption_per_week',
                'region_Central', 'region_Northeast', 'region_Northwest', 'region_Southeast', 'region_Southwest',
                'occupation_Construction Worker', 'occupation_Doctor', 'occupation_Driver', 'occupation_Engineer',
                'occupation_Lawyer', 'occupation_Manager', 'occupation_Nurse', 'occupation_Office Worker',
                'occupation_Retail Worker', 'occupation_Teacher', 'occupation_Technician',
                'exercise_level_High', 'exercise_level_Low', 'exercise_level_Moderate',
                'insurance_plan_Basic', 'insurance_plan_Gold', 'insurance_plan_Premium', 'insurance_plan_Standard'
            ]
            features_df = pd.DataFrame([features_dict])[nn_cols]
            features_scaled = scaler.transform(features_df)
            prediction = model.predict(features_scaled)[0]
            
        else:
            return jsonify({'error': f'Model {model_choice} is not supported.'}), 400
            
        return jsonify({
            'prediction': round(float(prediction), 2),
            'model_used': 'Neural Network (MLP)' if model_choice == 'nn' else model_choice.upper()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/model_status', methods=['GET'])
def model_status():
    """Check which models are available and loaded."""
    status = {
        'nn': {
            'available': find_file('neural_network_insurance_model.pkl') is not None,
            'scaler': find_file('neural_network_scaler.pkl') is not None
        },
        'svr': {
            'available': find_file('svr_insurance_model.pkl') is not None,
            'scaler': find_file('svr_scaler.pkl') is not None
        },
        'dt': {
            'available': find_file('decision_tree_insurance_model.pkl') is not None,
            'scaler': False
        }
    }
    return jsonify(status)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
