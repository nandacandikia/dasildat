import pandas as pd
import numpy as np
import os
import json
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

def main():
    dataset_path = r"C:\Users\Keisya\.gemini\antigravity\scratch\medical_insurance_knn\data\medical_insurance_cost_dataset.csv"
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")
        
    df = pd.read_csv(dataset_path, delimiter=';')
    print("Dataset loaded successfully. Rows:", len(df))
    
    # Create directories
    os.makedirs('models', exist_ok=True)
    os.makedirs('web_app', exist_ok=True)
    
    # ==========================================
    # 1. DECISION TREE (29 features)
    # ==========================================
    print("\nTraining Decision Tree model...")
    df_dt = df.copy()
    df_dt['gender'] = df_dt['gender'].map({'Male': 1, 'Female': 0})
    df_dt['smoker'] = df_dt['smoker'].map({'Yes': 1, 'No': 0})
    
    # One-hot encoding drop_first=True
    columns_to_encode = ['region', 'occupation', 'exercise_level', 'insurance_plan']
    df_dt = pd.get_dummies(df_dt, columns=columns_to_encode, drop_first=True, dtype=int)
    
    X_dt = df_dt.drop(columns=['customer_id', 'annual_medical_cost_usd'])
    y_dt = df_dt['annual_medical_cost_usd']
    
    # Let's align column ordering explicitly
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
    X_dt = X_dt[dt_cols]
    
    X_train_dt, X_test_dt, y_train_dt, y_test_dt = train_test_split(X_dt, y_dt, test_size=0.2, random_state=42)
    
    dt_model = DecisionTreeRegressor(max_depth=10, min_samples_leaf=6, min_samples_split=2, criterion='squared_error', random_state=42)
    dt_model.fit(X_train_dt, y_train_dt)
    
    # Eval
    y_pred_dt = dt_model.predict(X_test_dt)
    r2_dt = r2_score(y_test_dt, y_pred_dt)
    mae_dt = mean_absolute_error(y_test_dt, y_pred_dt)
    rmse_dt = np.sqrt(mean_squared_error(y_test_dt, y_pred_dt))
    print(f"Decision Tree - R2: {r2_dt:.4f}, MAE: ${mae_dt:.2f}, RMSE: ${rmse_dt:.2f}")
    
    # Save PKL
    joblib.dump(dt_model, os.path.join('models', 'decision_tree_insurance_model.pkl'))
    
    # Save JSON structure for PHP
    tree_ = dt_model.tree_
    def recurse_tree(node_id):
        if tree_.feature[node_id] != -2:  # split node
            return {
                "feature": int(tree_.feature[node_id]),
                "threshold": float(tree_.threshold[node_id]),
                "left": recurse_tree(tree_.children_left[node_id]),
                "right": recurse_tree(tree_.children_right[node_id])
            }
        else:  # leaf node
            return {
                "value": float(tree_.value[node_id][0][0])
            }
            
    dt_dict = recurse_tree(0)
    with open(os.path.join('web_app', 'dt_model_data.json'), 'w') as f:
        json.dump(dt_dict, f)
    print("Decision Tree exported!")
    
    # ==========================================
    # 2. SVR (31 features)
    # ==========================================
    print("\nTraining SVR model...")
    df_svr = df.copy()
    df_svr['smoker_bmi'] = df_svr['smoker'].map({'Yes': 1, 'No': 0}) * df_svr['bmi']
    df_svr['age_smoker'] = df_svr['age'] * df_svr['smoker'].map({'Yes': 1, 'No': 0})
    df_svr['gender'] = df_svr['gender'].map({'Male': 1, 'Female': 0})
    df_svr['smoker'] = df_svr['smoker'].map({'Yes': 1, 'No': 0})
    
    # One-hot encoding drop_first=True
    df_svr = pd.get_dummies(df_svr, columns=columns_to_encode, drop_first=True, dtype=int)
    
    X_svr = df_svr.drop(columns=['customer_id', 'annual_medical_cost_usd'])
    y_svr = df_svr['annual_medical_cost_usd']
    
    # Ensure SVR columns list order matching true dataset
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
    X_svr = X_svr[svr_cols]
    
    X_train_svr, X_test_svr, y_train_svr, y_test_svr = train_test_split(X_svr, y_svr, test_size=0.2, random_state=42)
    
    svr_scaler = StandardScaler()
    X_train_svr_scaled = svr_scaler.fit_transform(X_train_svr)
    X_test_svr_scaled = svr_scaler.transform(X_test_svr)
    
    svr_model = SVR(kernel='linear', C=100000, epsilon=0.2)
    svr_model.fit(X_train_svr_scaled, y_train_svr)
    
    # Eval
    y_pred_svr = svr_model.predict(X_test_svr_scaled)
    r2_svr = r2_score(y_test_svr, y_pred_svr)
    mae_svr = mean_absolute_error(y_test_svr, y_pred_svr)
    rmse_svr = np.sqrt(mean_squared_error(y_test_svr, y_pred_svr))
    print(f"SVR - R2: {r2_svr:.4f}, MAE: ${mae_svr:.2f}, RMSE: ${rmse_svr:.2f}")
    
    # Save PKL
    joblib.dump(svr_model, os.path.join('models', 'svr_insurance_model.pkl'))
    joblib.dump(svr_scaler, os.path.join('models', 'svr_scaler.pkl'))
    
    # Save JSON structure for PHP
    svr_dict = {
        "coef": svr_model.coef_[0].tolist(),
        "intercept": float(svr_model.intercept_[0]),
        "scaler_mean": svr_scaler.mean_.tolist(),
        "scaler_scale": svr_scaler.scale_.tolist()
    }
    with open(os.path.join('web_app', 'svr_model_data.json'), 'w') as f:
        json.dump(svr_dict, f)
    print("SVR exported!")
    
    # ==========================================
    # 3. NEURAL NETWORK (33 features)
    # ==========================================
    print("\nTraining Neural Network model...")
    df_nn = df.copy()
    df_nn['gender'] = df_nn['gender'].map({'Male': 1, 'Female': 0})
    df_nn['smoker'] = df_nn['smoker'].map({'Yes': 1, 'No': 0})
    
    # One-hot encoding drop_first=False
    df_nn = pd.get_dummies(df_nn, columns=['occupation', 'exercise_level', 'insurance_plan'], dtype=int)
    df_nn = pd.get_dummies(df_nn, columns=['region'], dtype=int)
    
    X_nn = df_nn.drop(columns=['customer_id', 'annual_medical_cost_usd'])
    y_nn = df_nn['annual_medical_cost_usd']
    
    # Ensure NN columns list order matching true dataset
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
    X_nn = X_nn[nn_cols]
    
    X_train_nn, X_test_nn, y_train_nn, y_test_nn = train_test_split(X_nn, y_nn, test_size=0.2, random_state=42)
    
    nn_scaler = StandardScaler()
    X_train_nn_scaled = nn_scaler.fit_transform(X_train_nn)
    X_test_nn_scaled = nn_scaler.transform(X_test_nn)
    
    nn_model = MLPRegressor(
        hidden_layer_sizes=(150, 75, 40),
        alpha=0.0005,
        learning_rate_init=0.001,
        activation='relu',
        max_iter=3000,
        early_stopping=True,
        random_state=42
    )
    nn_model.fit(X_train_nn_scaled, y_train_nn)
    
    # Eval
    y_pred_nn = nn_model.predict(X_test_nn_scaled)
    r2_nn = r2_score(y_test_nn, y_pred_nn)
    mae_nn = mean_absolute_error(y_test_nn, y_pred_nn)
    rmse_nn = np.sqrt(mean_squared_error(y_test_nn, y_pred_nn))
    print(f"Neural Network - R2: {r2_nn:.4f}, MAE: ${mae_nn:.2f}, RMSE: ${rmse_nn:.2f}")
    
    # Save PKL
    joblib.dump(nn_model, os.path.join('models', 'neural_network_insurance_model.pkl'))
    joblib.dump(nn_scaler, os.path.join('models', 'neural_network_scaler.pkl'))
    
    # Save JSON structure for PHP
    nn_dict = {
        "weights": [w.tolist() for w in nn_model.coefs_],
        "biases": [b.tolist() for b in nn_model.intercepts_],
        "scaler_mean": nn_scaler.mean_.tolist(),
        "scaler_scale": nn_scaler.scale_.tolist()
    }
    with open(os.path.join('web_app', 'neural_network_model_data.json'), 'w') as f:
        json.dump(nn_dict, f)
    print("Neural Network exported!")
    print("\nALL MODELS TRAINED AND EXPORTED SUCCESSFULLY!")

if __name__ == '__main__':
    main()
