import pandas as pd
import numpy as np
from faker import Faker
import random
import json
import os

fake = Faker()
random.seed(42)
np.random.seed(42)

def generate_student_data(n_students=500):
    """Generate synthetic student data"""
    
    # Skills database
    all_skills = {
        'Python': 0.9, 'Java': 0.8, 'JavaScript': 0.8, 'C++': 0.7,
        'SQL': 0.9, 'React': 0.7, 'Node.js': 0.7, 'Django': 0.6,
        'Flask': 0.6, 'TensorFlow': 0.5, 'PyTorch': 0.5, 'AWS': 0.6,
        'Docker': 0.6, 'Git': 0.9, 'Data Structures': 0.9,
        'Algorithms': 0.9, 'Machine Learning': 0.6, 'Deep Learning': 0.5
    }
    
    # Role requirements
    role_requirements = {
        'Software Developer': ['Python', 'Java', 'JavaScript', 'Data Structures', 'Algorithms', 'Git', 'SQL'],
        'Data Scientist': ['Python', 'SQL', 'Machine Learning', 'Statistics', 'TensorFlow'],
        'Frontend Developer': ['JavaScript', 'React', 'HTML/CSS', 'Git'],
        'Backend Developer': ['Python', 'Java', 'Node.js', 'SQL', 'MongoDB'],
        'DevOps Engineer': ['AWS', 'Docker', 'Kubernetes', 'Linux', 'Python'],
        'ML Engineer': ['Python', 'TensorFlow', 'PyTorch', 'Machine Learning', 'SQL']
    }
    
    students = []
    
    for i in range(n_students):
        # Select 3-7 random skills
        n_skills = random.randint(3, 7)
        student_skills = random.sample(list(all_skills.keys()), n_skills)
        
        # Projects (1-3)
        n_projects = random.randint(1, 3)
        
        # Internships (0-2)
        n_internships = random.randint(0, 2)
        
        # CGPA (normal distribution)
        cgpa = np.clip(np.random.normal(7.5, 1.0), 5.0, 10.0)
        
        # Calculate readiness score
        skill_score = sum(all_skills.get(skill, 0.5) for skill in student_skills) / len(student_skills) * 30
        project_score = min(n_projects * 12, 30)
        internship_score = min(n_internships * 15, 30)
        cgpa_score = (cgpa - 5) / 5 * 20
        readiness_score = round(skill_score + project_score + internship_score + cgpa_score, 2)
        
        placement_status = 'Placed' if readiness_score > 70 else 'Not Placed'
        
        student = {
            'student_id': f"STU{str(i+1).zfill(4)}",
            'name': fake.name(),
            'email': fake.email(),
            'branch': random.choice(['CSE', 'ECE', 'MECH', 'CIVIL', 'IT']),
            'year': random.choice([3, 4]),
            'cgpa': round(cgpa, 2),
            'skills': student_skills,
            'projects_count': n_projects,
            'internships_count': n_internships,
            'certifications': random.randint(0, 4),
            'placement_status': placement_status,
            'readiness_score': readiness_score
        }
        students.append(student)
    
    return students, role_requirements

if __name__ == "__main__":
    print("Generating synthetic data...")
    students, roles = generate_student_data(500)
    
    # Create data directory if it doesn't exist
    os.makedirs('../data', exist_ok=True)
    
    # Save to CSV - FIXED PATH
    df = pd.DataFrame(students)
    df.to_csv('../data/student_data.csv', index=False)
    
    # Save roles - FIXED PATH
    with open('../data/role_requirements.json', 'w') as f:
        json.dump(roles, f, indent=2)
    
    print(f"✅ Generated {len(students)} students")
    print(f"   Placed: {df[df['placement_status']=='Placed'].shape[0]}")
    print(f"   Avg readiness: {df['readiness_score'].mean():.2f}")
    print(f"   Data saved to: ../data/")