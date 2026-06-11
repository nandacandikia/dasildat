import numpy as np
import pandas as pd
import os

def generate_dataset(output_path, num_records=7500):
    np.random.seed(42)
    
    # 1. customer_id
    customer_ids = [f"MIC{i:06d}" for i in range(100001, 100001 + num_records)]
    
    # 2. age: integer, min 18, max 65
    age = np.random.randint(18, 66, size=num_records)
    
    # 3. gender: Male (approx 50%), Female (approx 50%)
    gender = np.random.choice(['Male', 'Female'], size=num_records, p=[0.505, 0.495])
    
    # 4. bmi: float, average 28.05, std 4.93, min 16, max 45
    bmi = np.random.normal(loc=28.05, scale=4.93, size=num_records)
    bmi = np.clip(bmi, 16.0, 45.0)
    bmi = np.round(bmi, 1)
    
    # 5. children: 0 to 5
    children = np.random.choice([0, 1, 2, 3, 4, 5], size=num_records, p=[0.28, 0.38, 0.18, 0.10, 0.04, 0.02])
    
    # 6. smoker: Yes (approx 20%), No (approx 80%)
    smoker = np.random.choice(['Yes', 'No'], size=num_records, p=[0.204, 0.796])
    
    # 7. region: Central, Northeast, Northwest, Southeast, Southwest
    region = np.random.choice(['Central', 'Northeast', 'Northwest', 'Southeast', 'Southwest'], size=num_records)
    
    # 8. occupation: 11 categories
    occupations = ['Driver', 'Doctor', 'Teacher', 'Engineer', 'Nurse', 'Lawyer', 'Accountant', 'Manager', 'Analyst', 'Artist', 'Student']
    occupation = np.random.choice(occupations, size=num_records)
    
    # 9. annual_income_usd: average 65344, std 24728, min 18000, max 176977
    annual_income = np.random.normal(loc=65344, scale=24728, size=num_records)
    annual_income = np.clip(annual_income, 18000, 176977)
    annual_income = annual_income.astype(int)
    
    # 10. exercise_level: Moderate, High, Low
    exercise_level = np.random.choice(['Low', 'Moderate', 'High'], size=num_records, p=[0.35, 0.45, 0.20])
    
    # 11. chronic_diseases: 0 to 5
    chronic_diseases = np.random.choice([0, 1, 2, 3, 4, 5], size=num_records, p=[0.55, 0.28, 0.11, 0.04, 0.015, 0.005])
    
    # 12. doctor_visits_per_year: 0 to 15, average ~4.7
    doctor_visits = np.random.poisson(lam=4.7, size=num_records)
    doctor_visits = np.clip(doctor_visits, 0, 15)
    
    # 13. hospitalizations_last_year: 0 to 3
    hospitalizations = np.random.choice([0, 1, 2, 3], size=num_records, p=[0.72, 0.23, 0.04, 0.01])
    
    # 14. alcohol_consumption_per_week: 0 to 14
    alcohol = np.random.randint(0, 15, size=num_records)
    
    # 15. insurance_plan: Basic, Standard, Premium, Gold
    insurance_plan = np.random.choice(['Basic', 'Standard', 'Premium', 'Gold'], size=num_records, p=[0.40, 0.35, 0.15, 0.10])
    
    # 16. Target: annual_medical_cost_usd
    # Let's create a realistic regression relation
    smoker_numeric = np.where(smoker == 'Yes', 1.0, 0.0)
    gender_numeric = np.where(gender == 'Male', 1.0, 0.0)
    
    base_cost = 2000.0
    cost = (
        base_cost + 
        (age * 220.0) +
        (bmi * 110.0) +
        (children * 350.0) +
        (smoker_numeric * 15000.0) +
        # Interaction between high BMI and smoker
        (smoker_numeric * np.maximum(0, bmi - 30.0) * 950.0) +
        (chronic_diseases * 1800.0) +
        (doctor_visits * 250.0) +
        (hospitalizations * 4200.0) +
        (gender_numeric * 200.0) +
        # Add random noise
        np.random.normal(loc=0, scale=800, size=num_records)
    )
    
    # Clip costs to match dataset boundaries (min 1500, max ~49332.68)
    cost = np.clip(cost, 1500.0, 49332.68)
    cost = np.round(cost, 2)
    
    # Create DataFrame
    df = pd.DataFrame({
        'customer_id': customer_ids,
        'age': age,
        'gender': gender,
        'bmi': bmi,
        'children': children,
        'smoker': smoker,
        'region': region,
        'occupation': occupation,
        'annual_income_usd': annual_income,
        'exercise_level': exercise_level,
        'chronic_diseases': chronic_diseases,
        'doctor_visits_per_year': doctor_visits,
        'hospitalizations_last_year': hospitalizations,
        'alcohol_consumption_per_week': alcohol,
        'insurance_plan': insurance_plan,
        'annual_medical_cost_usd': cost
    })
    
    # Save as CSV with semicolon delimiter
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, sep=';', index=False)
    print(f"Dataset successfully generated with {num_records} rows at {output_path}")

if __name__ == '__main__':
    generate_dataset(r"C:\Users\Keisya\.gemini\antigravity\scratch\medical_insurance_knn\data\medical_insurance_cost_dataset.csv")
