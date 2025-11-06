from fastapi import FastAPI
from app.api import routes_auth, routes_chat, routes_mood

app = FastAPI()

# include routers
app.include_router(routes_auth.router, prefix="/auth", tags=["Auth"])
app.include_router(routes_chat.router)
app.include_router(routes_mood.router, prefix="/mood", tags=["Mood"])
