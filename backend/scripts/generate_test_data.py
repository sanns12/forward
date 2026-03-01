import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from faker import Faker
import random
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
import hashlib
import binascii
from app.core.config import settings

fake = Faker()

def simple_hash(password):
    """Simple password hashing for development (NOT for production)"""
    return binascii.hexlify(hashlib.sha256(password.encode()).digest()).decode()

# Sample data
BRANCHES = ["Computer Science", "Electronics", "Mechanical", "Civil", "Electrical", "IT"]
SKILLS = ["Python", "Java", "SQL", "Machine Learning", "React", "Node.js", "C++", 
          "JavaScript", "Django", "Flask", "AWS", "Docker", "Kubernetes", "MongoDB"]
COMPANIES = ["Google", "Microsoft", "Amazon", "Facebook", "Apple", "Tesla", "Adobe", 
             "Oracle", "IBM", "Intel", "Infosys", "TCS", "Wipro", "Accenture"]
ROLES = ["Software Engineer", "Data Scientist", "Frontend Developer", "Backend Developer", 
         "DevOps Engineer", "ML Engineer", "Full Stack Developer", "Cloud Architect"]

async def generate_test_data():
    """Generate test data for MongoDB"""
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    # Clear existing data
    await db.users.delete_many({})
    await db.student_profiles.delete_many({})
    await db.opportunities.delete_many({})
    await db.applications.delete_many({})
    await db.placement_archive.delete_many({})
    
    print("🗑️  Cleared existing data")
    
    # Create admin user
    admin = {
        "email": "admin@college.edu",
        "username": "admin",
        "full_name": "Admin User",
        "hashed_password": simple_hash("admin123"),
        "role": "admin",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    admin_result = await db.users.insert_one(admin)
    admin_id = str(admin_result.inserted_id)
    print(f"✅ Created admin user")
    
    # Create 50 student users and profiles
    student_ids = []
    for i in range(1, 51):
        # Create user
        user = {
            "email": f"student{i}@college.edu",
            "username": f"student{i}",
            "full_name": fake.name(),
            "hashed_password": simple_hash("student123"),
            "role": "student",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        user_result = await db.users.insert_one(user)
        user_id = str(user_result.inserted_id)
        student_ids.append(user_id)
        
        # Create profile
        profile = {
            "user_id": user_id,
            "branch": random.choice(BRANCHES),
            "year": random.choice([3, 4]),
            "cgpa": round(random.uniform(6.0, 9.5), 2),
            "skills": random.sample(SKILLS, random.randint(3, 8)),
            "internships": [
                {
                    "company": random.choice(COMPANIES),
                    "role": random.choice(ROLES),
                    "duration": f"{random.randint(2, 6)} months",
                    "description": fake.text(max_nb_chars=200)
                }
                for _ in range(random.randint(0, 2))
            ],
            "projects": [
                {
                    "title": fake.catch_phrase(),
                    "description": fake.text(max_nb_chars=200),
                    "technologies": random.sample(SKILLS, random.randint(1, 4))
                }
                for _ in range(random.randint(1, 3))
            ],
            "certifications": [fake.word() for _ in range(random.randint(0, 3))],
            "placement_status": random.choice(["Not Placed", "Placed", "In Process"]),
            "readiness_score": round(random.uniform(0, 100), 2),
            "recommended_roles": random.sample(ROLES, random.randint(2, 4)),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Add placement details if placed
        if profile["placement_status"] == "Placed":
            profile["placed_company"] = random.choice(COMPANIES)
            profile["placed_role"] = random.choice(ROLES)
            profile["placed_package"] = round(random.uniform(5, 30), 2)
        
        await db.student_profiles.insert_one(profile)
    
    print(f"✅ Created 50 student users with profiles")
    
    # Create opportunities
    for _ in range(25):
        opp = {
            "title": f"{random.choice(ROLES)} at {random.choice(COMPANIES)}",
            "company": random.choice(COMPANIES),
            "role": random.choice(ROLES),
            "description": fake.text(max_nb_chars=500),
            "required_skills": random.sample(SKILLS, random.randint(3, 7)),
            "eligibility_criteria": {
                "min_cgpa": round(random.uniform(6.0, 8.0), 1),
                "branches": random.sample(BRANCHES, random.randint(1, 4)),
                "allowed_years": [4]
            },
            "type": random.choice(["internship", "placement"]),
            "location": random.choice(["Bangalore", "Hyderabad", "Pune", "Mumbai", "Delhi", "Chennai"]),
            "stipend_salary": random.choice(["20-25 LPA", "15-20 LPA", "10-15 LPA", "30-40k/month", "50-60k/month"]),
            "application_deadline": datetime.utcnow() + timedelta(days=random.randint(10, 60)),
            "is_active": random.choices([True, False], weights=[0.8, 0.2])[0],
            "created_by": admin_id,
            "created_at": datetime.utcnow()
        }
        await db.opportunities.insert_one(opp)
    
    print(f"✅ Created 25 opportunities")
    
    # Create placement archive entries
    for _ in range(40):
        archive = {
            "company": random.choice(COMPANIES),
            "role": random.choice(ROLES),
            "year": random.randint(2020, 2023),
            "student_name": fake.name(),
            "student_branch": random.choice(BRANCHES),
            "student_cgpa": round(random.uniform(7.0, 9.5), 2),
            "topics_discussed": random.sample(SKILLS + ["OOP", "DBMS", "OS", "Networking", "System Design"], 
                                            random.randint(3, 8)),
            "interview_experience": fake.text(max_nb_chars=1000),
            "preparation_tips": fake.text(max_nb_chars=500) if random.random() > 0.3 else None,
            "created_at": datetime.utcnow()
        }
        await db.placement_archive.insert_one(archive)
    
    print(f"✅ Created 40 placement archive entries")
    
    # Create some applications
    opportunities = await db.opportunities.find().to_list(length=100)
    for _ in range(30):
        if opportunities:
            student_id = random.choice(student_ids)
            opp = random.choice(opportunities)
            application = {
                "student_id": student_id,
                "opportunity_id": str(opp["_id"]),
                "status": random.choice(["Applied", "Shortlisted", "Selected", "Rejected"]),
                "applied_at": datetime.utcnow() - timedelta(days=random.randint(1, 30))
            }
            try:
                await db.applications.insert_one(application)
            except:
                pass
    
    print(f"✅ Created sample applications")
    
    # Print summary
    print("\n" + "="*50)
    print("📊 DATABASE GENERATION SUMMARY")
    print("="*50)
    print(f"Users: 51 (1 admin + 50 students)")
    print(f"Student Profiles: 50")
    print(f"Opportunities: 25")
    print(f"Applications: ~30")
    print(f"Archive Entries: 40")
    print("="*50)
    print("\n✅ Test data generated successfully!")
    print("\n🔑 Default logins:")
    print("   Admin: admin@college.edu / admin123")
    print("   Student: student1@college.edu / student123")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(generate_test_data())