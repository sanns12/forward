import pandas as pd
import numpy as np
from faker import Faker
import random
import json
import os

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

def generate_student_data(n_students=500):
    """Generate synthetic student data for ML training"""
    
    # Skills database with demand scores
    all_skills = {
        'Python': 0.9, 'Java': 0.8, 'JavaScript': 0.85, 'C++': 0.7,
        'SQL': 0.9, 'MongoDB': 0.7, 'React': 0.85, 'Node.js': 0.8,
        'Django': 0.7, 'Flask': 0.65, 'TensorFlow': 0.75, 'PyTorch': 0.7,
        'AWS': 0.8, 'Docker': 0.75, 'Git': 0.9, 'Data Structures': 0.85,
        'Algorithms': 0.85, 'Machine Learning': 0.8, 'Deep Learning': 0.7,
        'Computer Vision': 0.6, 'NLP': 0.65, 'DevOps': 0.7, 'Kubernetes': 0.65,
        'HTML/CSS': 0.8, 'REST APIs': 0.8, 'Linux': 0.7
    }
    
    # Role requirements
    role_requirements = {
        'Software Developer': ['Python', 'Java', 'JavaScript', 'Data Structures', 'Algorithms', 'Git', 'SQL'],
        'Data Scientist': ['Python', 'SQL', 'Machine Learning', 'Statistics', 'TensorFlow', 'Data Visualization'],
        'Frontend Developer': ['JavaScript', 'React', 'HTML/CSS', 'Git', 'UI/UX Basics'],
        'Backend Developer': ['Python', 'Java', 'Node.js', 'SQL', 'MongoDB', 'REST APIs'],
        'DevOps Engineer': ['AWS', 'Docker', 'Kubernetes', 'Linux', 'Python', 'CI/CD'],
        'ML Engineer': ['Python', 'TensorFlow', 'PyTorch', 'Machine Learning', 'SQL', 'Docker'],
        'Data Analyst': ['Python', 'SQL', 'Statistics', 'Excel', 'Data Visualization'],
        'Full Stack Developer': ['JavaScript', 'React', 'Node.js', 'Python', 'SQL', 'Git'],
        'Cloud Architect': ['AWS', 'Azure', 'Docker', 'Kubernetes', 'Linux', 'Python'],
        'Mobile Developer': ['Java', 'Kotlin', 'Swift', 'React Native']
    }
    
    students = []
    
    # Project descriptions for NLP
    project_templates = [
        "Developed a {tech} based application for {purpose} using {framework}. Implemented {feature1} and {feature2}.",
        "Built a {tech} system that {function} with {tech2}. Achieved {metric} improvement.",
        "Created a {type} platform using {tech} where users can {action}. Integrated {feature} for better experience."
    ]
    
    purposes = ['e-commerce', 'social media', 'data analysis', 'automation', 'AI', 'cloud computing']
    features = ['authentication', 'real-time updates', 'analytics', 'search', 'recommendations']
    
    for i in range(n_students):
        # Select 3-8 random skills
        n_skills = random.randint(3, 8)
        student_skills = random.sample(list(all_skills.keys()), n_skills)
        
        # Generate projects (1-3 projects)
        n_projects = random.randint(1, 3)
        projects = []
        for _ in range(n_projects):
            tech = random.choice(student_skills)
            project = random.choice(project_templates).format(
                tech=tech,
                purpose=random.choice(purposes),
                framework=random.choice(['Django', 'Flask', 'React', 'Node.js']),
                feature1=random.choice(features),
                feature2=random.choice(features),
                function='processes data',
                tech2=random.choice(student_skills),
                metric=random.choice(['30%', '50%', '2x', 'significant']),
                type=random.choice(['web', 'mobile', 'desktop']),
                action=random.choice(['analyze', 'visualize', 'manage']),
                feature=random.choice(features)
            )
            projects.append(project)
        
        # Generate internships (0-3)
        n_internships = random.randint(0, 3)
        internships = []
        for _ in range(n_internships):
            internship = {
                'company': fake.company(),
                'role': random.choice(list(role_requirements.keys())),
                'duration': random.choice(['3 months', '6 months', '1 year']),
                'description': fake.paragraph()
            }
            internships.append(internship)
        
        # Calculate CGPA (normal distribution: mean=7.5, std=1.0)
        cgpa = np.clip(np.random.normal(7.5, 1.0), 5.0, 10.0)
        
        # Calculate readiness score based on skills, projects, internships, CGPA
        readiness_score = calculate_readiness_score(
            student_skills, n_projects, n_internships, cgpa, all_skills
        )
        
        # Determine placement status based on readiness
        placement_status = 'Placed' if readiness_score > 70 else 'Not Placed'
        
        student = {
            'student_id': f"STU{str(i+1).zfill(4)}",
            'name': fake.name(),
            'email': fake.email(),
            'branch': random.choice(['CSE', 'ECE', 'MECH', 'CIVIL', 'IT']),
            'year': random.choice([3, 4]),
            'cgpa': round(cgpa, 2),
            'skills': student_skills,
            'projects': projects,
            'internships': internships,
            'internships_count': n_internships,
            'projects_count': n_projects,
            'certifications': random.randint(0, 5),
            'placement_status': placement_status,
            'readiness_score': readiness_score
        }
        students.append(student)
    
    return students, role_requirements

def calculate_readiness_score(skills, n_projects, n_internships, cgpa, all_skills):
    """Calculate placement readiness score"""
    # Skill score (based on skill popularity/demand)
    skill_score = sum(all_skills.get(skill, 0.5) for skill in skills) / len(skills) * 30
    
    # Projects score
    project_score = min(n_projects * 10, 30)
    
    # Internships score
    internship_score = min(n_internships * 15, 30)
    
    # CGPA score
    cgpa_score = (cgpa - 5) / 5 * 20
    
    total_score = skill_score + project_score + internship_score + cgpa_score
    return round(min(total_score, 100), 2)

if __name__ == "__main__":
    # Create directories if they don't exist
    os.makedirs('ml_models/data', exist_ok=True)
    os.makedirs('ml_models/models', exist_ok=True)
    
    print("Generating synthetic student data...")
    students, role_requirements = generate_student_data(500)
    
    # Save to CSV
    df = pd.DataFrame(students)
    df.to_csv('ml_models/data/student_data.csv', index=False)
    
    # Save role requirements
    with open('ml_models/data/role_requirements.json', 'w') as f:
        json.dump(role_requirements, f, indent=2)
    
    # Save student data as JSON for MongoDB import
    with open('ml_models/data/students_for_db.json', 'w') as f:
        json.dump(students, f, indent=2)
    
    print(f"✅ Generated {len(students)} student records")
    print(f"📊 Average readiness score: {df['readiness_score'].mean():.2f}")
    print(f"🎯 Placed students: {df[df['placement_status'] == 'Placed'].shape[0]}")
    print("💾 Data saved to ml_models/data/")