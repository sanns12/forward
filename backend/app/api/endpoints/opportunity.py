from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from app.db.mongodb import get_db

router = APIRouter()

@router.get("/opportunities")
async def get_opportunities(
    type: Optional[str] = None,
    company: Optional[str] = None,
    skip: int = 0, 
    limit: int = 100, 
    db=Depends(get_db)
):
    """Get all opportunities with filters"""
    query = {"is_active": True}
    
    if type:
        query["type"] = type
    if company:
        query["company"] = {"$regex": company, "$options": "i"}
    
    cursor = db.opportunities.find(query).skip(skip).limit(limit)
    opportunities = await cursor.to_list(length=limit)
    
    # Convert ObjectId to string
    for opp in opportunities:
        opp["id"] = str(opp["_id"])
        del opp["_id"]
    
    return opportunities

@router.post("/opportunities", status_code=status.HTTP_201_CREATED)
async def create_opportunity(opportunity: dict, created_by: str, db=Depends(get_db)):
    """Create a new opportunity"""
    opportunity["created_by"] = created_by
    opportunity["created_at"] = datetime.utcnow()
    opportunity["is_active"] = True
    
    result = await db.opportunities.insert_one(opportunity)
    new_opp = await db.opportunities.find_one({"_id": result.inserted_id})
    
    # Convert ObjectId to string
    new_opp["id"] = str(new_opp["_id"])
    del new_opp["_id"]
    
    return new_opp

@router.put("/opportunities/{opportunity_id}")
async def update_opportunity(opportunity_id: str, opportunity_update: dict, db=Depends(get_db)):
    """Update an opportunity"""
    if not ObjectId.is_valid(opportunity_id):
        raise HTTPException(status_code=400, detail="Invalid opportunity ID format")
    
    result = await db.opportunities.update_one(
        {"_id": ObjectId(opportunity_id)},
        {"$set": opportunity_update}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    updated_opp = await db.opportunities.find_one({"_id": ObjectId(opportunity_id)})
    
    # Convert ObjectId to string
    updated_opp["id"] = str(updated_opp["_id"])
    del updated_opp["_id"]
    
    return updated_opp

@router.post("/applications")
async def apply_to_opportunity(application: dict, db=Depends(get_db)):
    """Apply to an opportunity"""
    # Check if already applied
    existing = await db.applications.find_one({
        "student_id": application["student_id"],
        "opportunity_id": application["opportunity_id"]
    })
    
    if existing:
        raise HTTPException(status_code=400, detail="Already applied to this opportunity")
    
    application["applied_at"] = datetime.utcnow()
    application["status"] = "Applied"
    
    result = await db.applications.insert_one(application)
    new_app = await db.applications.find_one({"_id": result.inserted_id})
    
    # Convert ObjectId to string
    new_app["id"] = str(new_app["_id"])
    del new_app["_id"]
    
    return new_app

@router.get("/applications/student/{student_id}")
async def get_student_applications(student_id: str, db=Depends(get_db)):
    """Get all applications for a student"""
    cursor = db.applications.find({"student_id": student_id})
    applications = await cursor.to_list(length=100)
    
    # Convert ObjectId to string
    for app in applications:
        app["id"] = str(app["_id"])
        del app["_id"]
    
    return applications