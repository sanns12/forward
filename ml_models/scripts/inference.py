import pickle
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import json
import os

class MLInference:
    def __init__(self):
        """Load all trained models"""
        print("Loading ML models...")
        
        # Get the current file's directory (scripts folder)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up one level to ml_models folder
        base_path = os.path.dirname(current_dir)
        
        # Define model paths
        models = {
            'readiness': os.path.join(base_path, 'models/readiness_model.pkl'),
            'skill_binarizer': os.path.join(base_path, 'models/skill_binarizer.pkl'),
            'feature_columns': os.path.join(base_path, 'models/feature_columns.pkl'),
            'role_vectors': os.path.join(base_path, 'models/role_vectors.pkl'),
            'all_skills': os.path.join(base_path, 'models/all_skills.pkl'),
            'role_requirements': os.path.join(base_path, 'data/role_requirements.json')
        }
        
        # Check if all model files exist
        for name, path in models.items():
            if not os.path.exists(path):
                print(f"❌ Error: {name} not found at {path}")
                print("Please run train_models.py first!")
                raise FileNotFoundError(f"Missing file: {path}")
        
        # Load all models
        with open(models['readiness'], 'rb') as f:
            self.readiness_model = pickle.load(f)
        
        with open(models['skill_binarizer'], 'rb') as f:
            self.skill_binarizer = pickle.load(f)
        
        with open(models['feature_columns'], 'rb') as f:
            self.feature_columns = pickle.load(f)
        
        with open(models['role_vectors'], 'rb') as f:
            self.role_vectors = pickle.load(f)
        
        with open(models['all_skills'], 'rb') as f:
            self.all_skills = pickle.load(f)
        
        with open(models['role_requirements'], 'r') as f:
            self.role_requirements = json.load(f)
        
        print("✅ Models loaded successfully!")
    
    def predict_readiness(self, student_data):
        """
        Predict placement readiness score
        
        Args:
            student_data: dict with keys - skills, cgpa, internships_count, projects_count, certifications
        
        Returns:
            dict with readiness_score and confidence
        """
        # Transform skills
        skill_features = self.skill_binarizer.transform([student_data['skills']])
        skill_df = pd.DataFrame(skill_features, columns=self.skill_binarizer.classes_)
        
        # Create numeric features
        numeric_features = pd.DataFrame([{
            'cgpa': student_data['cgpa'],
            'internships_count': student_data.get('internships_count', 0),
            'projects_count': student_data.get('projects_count', 0),
            'certifications': student_data.get('certifications', 0)
        }])
        
        # Combine
        X = pd.concat([skill_df, numeric_features], axis=1)
        
        # Add missing columns
        for col in self.feature_columns:
            if col not in X.columns:
                X[col] = 0
        
        X = X[self.feature_columns]
        
        # Predict
        score = self.readiness_model.predict(X)[0]
        confidence = min(0.95, max(0.70, score / 100))
        
        return {
            'readiness_score': round(float(score), 2),
            'confidence': round(float(confidence), 2)
        }
    
    def recommend_roles(self, student_data, top_n=5):
        """
        Recommend roles based on student skills
        
        Args:
            student_data: dict with 'skills' list
            top_n: number of recommendations
        
        Returns:
            list of role recommendations with match percentages
        """
        # Create student skill vector
        student_vector = [1 if skill in student_data['skills'] else 0 for skill in self.all_skills]
        
        # Calculate similarity with each role
        recommendations = []
        for role, role_vector in self.role_vectors.items():
            similarity = cosine_similarity([student_vector], [role_vector])[0][0]
            match_pct = similarity * 100
            
            required_skills = self.role_requirements.get(role, [])
            missing_skills = [s for s in required_skills if s not in student_data['skills']]
            
            recommendations.append({
                'role': role,
                'match_percentage': round(match_pct, 2),
                'required_skills': required_skills,
                'missing_skills': missing_skills[:3]
            })
        
        recommendations.sort(key=lambda x: x['match_percentage'], reverse=True)
        return recommendations[:top_n]
    
    def analyze_skill_gap(self, student_data, role):
        """
        Analyze skill gap for a specific role
        
        Args:
            student_data: dict with 'skills' list
            role: role name
        
        Returns:
            dict with gap analysis
        """
        if role not in self.role_requirements:
            return {'error': f'Role {role} not found'}
        
        required_skills = self.role_requirements[role]
        student_skills = student_data.get('skills', [])
        
        matched_skills = [s for s in required_skills if s in student_skills]
        missing_skills = [s for s in required_skills if s not in student_skills]
        
        coverage = (len(matched_skills) / len(required_skills)) * 100 if required_skills else 0
        
        severity = 'High' if coverage < 40 else 'Medium' if coverage < 70 else 'Low'
        
        return {
            'role': role,
            'required_skills': required_skills,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'coverage_percentage': round(coverage, 2),
            'gap_severity': severity
        }

# Test the inference
if __name__ == "__main__":
    try:
        ml = MLInference()
        
        # Test student
        test_student = {
            'skills': ['Python', 'SQL', 'Data Structures', 'Machine Learning'],
            'cgpa': 8.5,
            'internships_count': 1,
            'projects_count': 2,
            'certifications': 2
        }
        
        print("\n📊 Testing Predictions:")
        print("-" * 50)
        
        # Test readiness
        readiness = ml.predict_readiness(test_student)
        print(f"Readiness Score: {readiness['readiness_score']}% (confidence: {readiness['confidence']})")
        
        # Test recommendations
        recommendations = ml.recommend_roles(test_student, top_n=3)
        print("\nTop Role Recommendations:")
        for rec in recommendations:
            print(f"  • {rec['role']}: {rec['match_percentage']}% match")
            if rec['missing_skills']:
                print(f"    Missing: {', '.join(rec['missing_skills'])}")
        
        # Test skill gap
        gap = ml.analyze_skill_gap(test_student, 'Data Scientist')
        print(f"\nSkill Gap Analysis (Data Scientist):")
        print(f"  Coverage: {gap['coverage_percentage']}%")
        print(f"  Severity: {gap['gap_severity']}")
        if gap['missing_skills']:
            print(f"  Missing: {', '.join(gap['missing_skills'])}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nMake sure you have run:")
        print("1. python generate_data.py")
        print("2. python train_models.py")