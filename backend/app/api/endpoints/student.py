from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from app.db.mongodb import get_db

router = APIRouter()

def convert_objectid_to_str(obj):
    """Convert ObjectId to string in a document"""
    if obj is None:
        return None
    if "_id" in obj:
        obj["id"] = str(obj["_id"])
        del obj["_id"]
    return obj

@router.get("/profiles")
async def get_all_profiles(skip: int = 0, limit: int = 100, db=Depends(get_db)):
    """Get all student profiles with pagination"""
    cursor = db.student_profiles.find().skip(skip).limit(limit)
    profiles = await cursor.to_list(length=limit)
    
    # Convert ObjectId to string for each profile
    for profile in profiles:
        profile["id"] = str(profile["_id"])
        del profile["_id"]
    
    return profiles

@router.get("/profile/{user_id}")
async def get_student_profile(user_id: str, db=Depends(get_db)):
    """Get student profile by user ID"""
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID format")
    
    profile = await db.student_profiles.find_one({"user_id": user_id})
    if not profile:
        raise HTTPException(status_code=404, detail="Student profile not found")
    
    # Convert ObjectId to string
    profile["id"] = str(profile["_id"])
    del profile["_id"]
    
    return profile

@router.post("/profile", status_code=status.HTTP_201_CREATED)
async def create_student_profile(user_id: str, profile: dict, db=Depends(get_db)):
    """Create a new student profile"""
    # Check if profile already exists
    existing = await db.student_profiles.find_one({"user_id": user_id})
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists for this user")
    
    # Add timestamps
    profile["user_id"] = user_id
    profile["created_at"] = datetime.utcnow()
    profile["updated_at"] = datetime.utcnow()
    
    result = await db.student_profiles.insert_one(profile)
    new_profile = await db.student_profiles.find_one({"_id": result.inserted_id})
    
    # Convert ObjectId to string
    new_profile["id"] = str(new_profile["_id"])
    del new_profile["_id"]
    
    return new_profile

@router.put("/profile/{profile_id}")
async def update_student_profile(profile_id: str, profile_update: dict, db=Depends(get_db)):
    """Update student profile"""
    if not ObjectId.is_valid(profile_id):
        raise HTTPException(status_code=400, detail="Invalid profile ID format")
    
    # Add updated timestamp
    profile_update["updated_at"] = datetime.utcnow()
    
    result = await db.student_profiles.update_one(
        {"_id": ObjectId(profile_id)},
        {"$set": profile_update}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found or no changes made")
    
    updated_profile = await db.student_profiles.find_one({"_id": ObjectId(profile_id)})
    
    # Convert ObjectId to string
    updated_profile["id"] = str(updated_profile["_id"])
    del updated_profile["_id"]
    
    return updated_profile

@router.delete("/profile/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_student_profile(profile_id: str, db=Depends(get_db)):
    """Delete student profile"""
    if not ObjectId.is_valid(profile_id):
        raise HTTPException(status_code=400, detail="Invalid profile ID format")
    
    result = await db.student_profiles.delete_one({"_id": ObjectId(profile_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found")