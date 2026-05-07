from fastapi import APIRouter, HTTPException, Depends
from passlib.context import CryptContext
from bson import ObjectId
from datetime import datetime
from models.user import UserCreate, UserLogin, UserUpdate, UserResponse, TokenResponse
from middleware.auth import create_access_token, get_current_user
from database import get_database

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def user_to_response(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "phone": user.get("phone", ""),
        "address": user.get("address"),
        "avatar": user.get("avatar", ""),
        "created_at": user.get("created_at", datetime.utcnow())
    }

@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    db = get_database()
    
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = pwd_context.hash(user_data.password)
    
    user_doc = {
        "name": user_data.name,
        "email": user_data.email,
        "password": hashed_password,
        "role": user_data.role,
        "phone": user_data.phone,
        "address": None,
        "avatar": "",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    token = create_access_token({"sub": str(result.inserted_id)})
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user_to_response(user_doc)
    }

@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    db = get_database()
    
    user = await db.users.find_one({"email": user_data.email})
    if not user or not pwd_context.verify(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_access_token({"sub": str(user["_id"])})
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user_to_response(user)
    }

@router.get("/me", response_model=UserResponse)
async def get_profile(current_user: dict = Depends(get_current_user)):
    return user_to_response(current_user)

@router.put("/me", response_model=UserResponse)
async def update_profile(update_data: UserUpdate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    update_fields = {}
    if update_data.name is not None:
        update_fields["name"] = update_data.name
    if update_data.phone is not None:
        update_fields["phone"] = update_data.phone
    if update_data.address is not None:
        update_fields["address"] = update_data.address.dict()
    if update_data.avatar is not None:
        update_fields["avatar"] = update_data.avatar
    
    if update_fields:
        update_fields["updated_at"] = datetime.utcnow()
        await db.users.update_one(
            {"_id": ObjectId(current_user["id"])},
            {"$set": update_fields}
        )
    
    updated_user = await db.users.find_one({"_id": ObjectId(current_user["id"])})
    return user_to_response(updated_user)
