from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from app.db.mongodb import get_db

router = APIRouter()

@router.get("/archive")
async def get_archive(
    company: Optional[str] = None,
    role: Optional[str] = None,
    year: Optional[int] = None,
    branch: Optional[str] = None,
    skip: int = 0, 
    limit: int = 100, 
    db=Depends(get_db)
):
    """Get placement archive with filters"""
    query = {}
    
    if company:
        query["company"] = {"$regex": company, "$options": "i"}
    if role:
        query["role"] = {"$regex": role, "$options": "i"}
    if year:
        query["year"] = year
    if branch:
        query["student_branch"] = branch
    
    cursor = db.placement_archive.find(query).skip(skip).limit(limit).sort("year", -1)
    archives = await cursor.to_list(length=limit)
    
    # Convert ObjectId to string
    for entry in archives:
        entry["id"] = str(entry["_id"])
        del entry["_id"]
    
    return archives

@router.post("/archive", status_code=status.HTTP_201_CREATED)
async def add_to_archive(archive_entry: dict, db=Depends(get_db)):
    """Add a new placement experience to archive"""
    archive_entry["created_at"] = datetime.utcnow()
    
    result = await db.placement_archive.insert_one(archive_entry)
    new_entry = await db.placement_archive.find_one({"_id": result.inserted_id})
    
    # Convert ObjectId to string
    new_entry["id"] = str(new_entry["_id"])
    del new_entry["_id"]
    
    return new_entry

@router.get("/archive/{entry_id}")
async def get_archive_entry(entry_id: str, db=Depends(get_db)):
    """Get specific archive entry"""
    if not ObjectId.is_valid(entry_id):
        raise HTTPException(status_code=400, detail="Invalid entry ID format")
    
    entry = await db.placement_archive.find_one({"_id": ObjectId(entry_id)})
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    
    # Convert ObjectId to string
    entry["id"] = str(entry["_id"])
    del entry["_id"]
    
    return entry