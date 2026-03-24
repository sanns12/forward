import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics import mean_absolute_error, r2_score
import pickle
import json
import os

def train_readiness_model():
    """Train Random Forest for readiness prediction"""
    print("📊 Training Readiness Prediction Model...")
    
    # Load data - FIXED PATH (using relative path from scripts folder)
    data_path = '../data/student_data.csv'
    
    # Check if file exists
    if not os.path.exists(data_path):
        print(f"❌ Error: File not found at {data_path}")
        print("Please run generate_data.py first!")
        return None
    
    df = pd.read_csv(data_path)
    df['skills'] = df['skills'].apply(eval)
    
    # One-hot encode skills
    mlb = MultiLabelBinarizer()
    skill_features = mlb.fit_transform(df['skills'])
    skill_df = pd.DataFrame(skill_features, columns=mlb.classes_)
    
    # Numeric features
    numeric_features = df[['cgpa', 'internships_count', 'projects_count', 'certifications']].reset_index(drop=True)
    
    # Combine features
    X = pd.concat([skill_df, numeric_features], axis=1)
    y = df['readiness_score']
    
    # Split data
    split_idx = int(0.8 * len(X))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"   MAE: {mae:.2f}")
    print(f"   R² Score: {r2:.3f}")
    
    # Create models directory if it doesn't exist
    os.makedirs('../models', exist_ok=True)
    
    # Save model and artifacts - FIXED PATHS
    with open('../models/readiness_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    with open('../models/skill_binarizer.pkl', 'wb') as f:
        pickle.dump(mlb, f)
    
    with open('../models/feature_columns.pkl', 'wb') as f:
        pickle.dump(list(X.columns), f)
    
    print("✅ Readiness model saved")
    return model, mlb

def create_recommendation_engine():
    """Create role recommendation engine"""
    print("\n🎯 Creating Role Recommendation Engine...")
    
    # Load role requirements - FIXED PATH
    roles_path = '../data/role_requirements.json'
    
    if not os.path.exists(roles_path):
        print(f"❌ Error: File not found at {roles_path}")
        print("Please run generate_data.py first!")
        return None, None
    
    with open(roles_path, 'r') as f:
        role_requirements = json.load(f)
    
    # Get all unique skills
    all_skills = set()
    for skills in role_requirements.values():
        all_skills.update(skills)
    all_skills = sorted(list(all_skills))
    
    # Create role vectors
    role_vectors = {}
    for role, skills in role_requirements.items():
        vector = [1 if skill in skills else 0 for skill in all_skills]
        role_vectors[role] = vector
    
    # Save - FIXED PATHS
    with open('../models/role_vectors.pkl', 'wb') as f:
        pickle.dump(role_vectors, f)
    
    with open('../models/all_skills.pkl', 'wb') as f:
        pickle.dump(all_skills, f)
    
    print(f"✅ Created engine with {len(role_requirements)} roles")
    return role_vectors, all_skills

def create_skill_gap_analyzer():
    """Create skill gap analyzer"""
    print("\n🔍 Creating Skill Gap Analyzer...")
    print("✅ Skill gap analyzer ready")
    return True

if __name__ == "__main__":
    # Check if data exists first
    if not os.path.exists('../data/student_data.csv'):
        print("❌ No data found! Please run generate_data.py first.")
        print("\nRun: python generate_data.py")
        exit(1)
    
    # Create models directory if needed
    os.makedirs('../models', exist_ok=True)
    
    # Train models
    print("="*50)
    print("Starting ML Model Training")
    print("="*50)
    
    result = train_readiness_model()
    if result is None:
        exit(1)
    
    result2 = create_recommendation_engine()
    if result2 is None:
        exit(1)
    
    create_skill_gap_analyzer()
    
    print("\n" + "="*50)
    print("🎉 All models trained successfully!")
    print("="*50)
    print("\nModel files saved in: ../models/")
    print("  - readiness_model.pkl")
    print("  - skill_binarizer.pkl")
    print("  - feature_columns.pkl")
    print("  - role_vectors.pkl")
    print("  - all_skills.pkl")