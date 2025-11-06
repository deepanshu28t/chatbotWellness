# from fastapi import APIRouter, HTTPException
# from ..db import crud
# from ..utils.jwt_handler import create_token
# from ..models.schemas import LoginRequest, TokenResponse
#
# router = APIRouter(prefix="/auth", tags=["auth"])
#
# @router.post("/login", response_model=TokenResponse)
# def login(request: LoginRequest):
#     user = crud.get_user_by_email(request.email)
#     if not user or user["password"] != request.password:  # ⚠️ In production: hash & verify
#         raise HTTPException(status_code=401, detail="Invalid credentials")
#     token = create_token(str(user["_id"]))
#     return {"access_token": token}

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..utils.jwt_handler import create_token
router = APIRouter()

# Login request model
class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
async def login(request: LoginRequest):
    # ✅ Dummy user check
    if request.email == "demo@gmail.com" and request.password == "demo_pass":
        token = create_token({"sub": request.email})
        return {"access_token": token, "token_type": "bearer"}
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")
