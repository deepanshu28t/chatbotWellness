from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..utils.jwt_handler import verify_token
from ..db import crud
from ..utils.mood_analyzer import analyze_mood
router = APIRouter(prefix="/mood", tags=["mood"])
http_bearer = HTTPBearer()

@router.get("/last5")
def last5(credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
    user_id = verify_token(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    chats = crud.get_last_chats(user_id, 5)
    moods = [c.get("mood", "unknown") for c in chats]
    return {"user_id": user_id, "last5_moods": moods}
