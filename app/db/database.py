# app/db/database.py
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "Liveis_Chatbot")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Collections
users_collection = db["users"]                # stores user profiles
chats_collection = db["chats"]                # raw chat messages
sessions_collection = db["sessions"]          # one document per session
session_summaries_collection = db["summaries"]  # summaries after session ends

# Indexes for efficiency
try:
    # Chats
    chats_collection.create_index([("user_id", 1)])
    chats_collection.create_index([("session_id", 1)])

    # Sessions
    sessions_collection.create_index([("user_id", 1)])
    sessions_collection.create_index([("session_id", 1)], unique=True)

    # Summaries
    session_summaries_collection.create_index([("session_id", 1)], unique=True)
    session_summaries_collection.create_index([("user_id", 1)])

except Exception:
    # Ignore index errors at import time
    pass
