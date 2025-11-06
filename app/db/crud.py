# from datetime import datetime
# from bson import ObjectId
# from .database import chats_collection, sessions_collection, db
#
# # --- Collections ---
# user_memory_collection = db["user_memory"]
# summaries_collection = db["summaries"]   # optional lightweight summaries
#
# # ----------------- CHAT LOGS -----------------
# def save_chat(user_id, user_message, bot_reply, mood, mood_score, session_id, mode="therapist"):
#     chat_doc = {
#         "user_id": user_id,
#         "session_id": session_id,
#         "user_message": user_message,
#         "bot_reply": bot_reply,
#         "mood": mood,
#         "mood_score": mood_score,
#         "mode": mode,
#         "timestamp": datetime.utcnow()
#     }
#     chats_collection.insert_one(chat_doc)
#
#
# # ----------------- SESSION SUMMARIES -----------------
# # def save_session_summary_to_sessions(summary: dict):
# #     """
# #     Save full session summary into `sessions_collection`.
# #     Used at endChat.
# #     """
# #     sessions_collection.insert_one(summary)
# #
# #
# # def get_last_session_summary(user_id: str):
# #     return sessions_collection.find_one(
# #         {"user_id": user_id},
# #         sort=[("timestamp", -1)],
# #         projection={"_id": 0}
# #     )
# #
# #
# # def get_user_session_summaries_from_sessions(user_id: str, limit: int = 3):
# #     """
# #     Fetch the last N session summaries from `sessions_collection`.
# #     """
# #     summaries = list(
# #         sessions_collection.find(
# #             {"user_id": user_id},
# #             {"_id": 0}
# #         ).sort("timestamp", -1).limit(limit)
# #     )
# #     return summaries
# #
# #
# # # ----------------- MASTER SUMMARY -----------------
# # def get_user_master_summary(user_id: str):
# #     return user_memory_collection.find_one({"user_id": user_id}, {"_id": 0})
# #
# #
# # def create_user_master_summary(user_id: str, summary_text: str):
# #     user_memory_collection.insert_one({
# #         "user_id": user_id,
# #         "summary_text": summary_text,
# #         "last_updated": datetime.utcnow()
# #     })
# #
# #
# # def update_user_master_summary(user_id: str, summary_text: str):
# #     user_memory_collection.update_one(
# #         {"user_id": user_id},
# #         {"$set": {"summary_text": summary_text, "last_updated": datetime.utcnow()}}
# #     )
# #
# #
# # # ----------------- LIGHTWEIGHT SUMMARIES (OPTIONAL) -----------------
# # def save_session_summary_to_summaries(user_id: str, session_id: str, summary_text: str):
# #     """
# #     Store a lightweight version of session summary into `summaries_collection`.
# #     (Optional, if you want faster retrieval instead of pulling full session logs)
# #     """
# #     result = summaries_collection.insert_one({
# #         "user_id": user_id,
# #         "session_id": session_id,
# #         "summary": summary_text,
# #         "created_at": datetime.utcnow()
# #     })
# #     return str(result.inserted_id)
# #
# #
# # def get_user_session_summaries_from_summaries(user_id: str, limit: int = 3):
# #     """
# #     Fetch latest N summaries from `summaries_collection`.
# #     """
# #     cursor = summaries_collection.find(
# #         {"user_id": user_id}
# #     ).sort("created_at", -1).limit(limit)
# #
# #     summaries = []
# #     for doc in cursor:
# #         doc["_id"] = str(doc["_id"])
# #         summaries.append(doc)
# #
# #     return summaries
# def save_session_summary(summary: dict):
#     """
#     Save the session summary in DB.
#     Ensure all ObjectIds are converted to strings.
#     """
#     # Convert any ObjectId in messages to string
#     def convert_objid(obj):
#         if isinstance(obj, list):
#             return [convert_objid(i) for i in obj]
#         elif isinstance(obj, dict):
#             return {k: convert_objid(v) for k, v in obj.items()}
#         elif isinstance(obj, ObjectId):
#             return str(obj)
#         else:
#             return obj
#
#     safe_summary = convert_objid(summary)
#     result = sessions_collection.insert_one(safe_summary)
#     return str(result.inserted_id)
#
# # Fetch last session summary (single)
# def get_last_session_summary(user_id: str):
#     doc = sessions_collection.find_one(
#         {"user_id": user_id},
#         sort=[("timestamp", -1)]
#     )
#     if not doc:
#         return None
#     doc["_id"] = str(doc["_id"])
#     return doc
#
# # Fetch multiple past session summaries
# def get_user_session_summaries(user_id: str, limit: int = 5):
#     cursor = sessions_collection.find(
#         {"user_id": user_id}
#     ).sort("timestamp", -1).limit(limit)
#
#     summaries = []
#     for doc in cursor:
#         doc["_id"] = str(doc["_id"])
#         summaries.append(doc)
#     return summaries
# def get_user_session_summaries_history(user_id: str):
#     cursor = sessions_collection.find(
#         {"user_id": user_id}
#     ).sort("timestamp", -1)
#
#     summaries = []
#     for doc in cursor:
#         doc["_id"] = str(doc["_id"])
#         summaries.append(doc)
#     return summaries
# # Master summary collection
# def get_user_master_summary(user_id: str):
#     doc = user_memory_collection.find_one({"user_id": user_id})
#     if doc:
#         doc["_id"] = str(doc["_id"])
#     return doc
#
# def create_user_master_summary(user_id: str, summary_text: str):
#     user_memory_collection.insert_one({
#         "user_id": user_id,
#         "summary_text": summary_text,
#         "last_updated": datetime.utcnow()
#     })
#
# def update_user_master_summary(user_id: str, summary_text: str):
#     user_memory_collection.update_one(
#         {"user_id": user_id},
#         {"$set": {"summary_text": summary_text, "last_updated": datetime.utcnow()}}
#     )
#
#
# app/db/crud.py
from datetime import datetime
from .database import (
    chats_collection,
    sessions_collection,
    session_summaries_collection,
)

def create_session(user_id: str, session_id: str, mode: str = "therapist"):
    """Create a new chat session for a user"""
    session_doc = {
        "user_id": user_id,
        "session_id": session_id,
        "mode": mode,
        "active": True,
        "created_at": datetime.utcnow(),
        "ended_at": None,
    }
    sessions_collection.insert_one(session_doc)
    return session_doc


def get_active_session(user_id: str):
    """Get the active session for a user"""
    return sessions_collection.find_one({"user_id": user_id, "active": True})


def end_session(user_id: str, session_id: str):
    """Mark session inactive"""
    sessions_collection.update_one(
        {"user_id": user_id, "session_id": session_id},
        {"$set": {"active": False, "ended_at": datetime.utcnow()}}
    )


def save_chat(user_id: str, session_id: str, user_message: str, bot_reply: str, mood: str, mood_score: float,mode:str):
    """Save a single chat exchange"""
    chat_doc = {
        "user_id": user_id,
        "session_id": session_id,
        "user_message": user_message,
        "bot_reply": bot_reply,
        "mood": mood,
        "mood_score": mood_score,
        "mode": mode,
        "timestamp": datetime.utcnow()
    }
    chats_collection.insert_one(chat_doc)
    return chat_doc


def get_chats(session_id: str):
    """Retrieve all chats for a session"""
    return list(chats_collection.find({"session_id": session_id}).sort("timestamp", 1))



def save_session_summary(summary: dict):
    """Save a session summary (one per session)"""
    session_summaries_collection.update_one(
        {"session_id": summary["session_id"]},
        {"$set": summary},
        upsert=True
    )
def get_user_session_summaries(user_id: str, limit: int = 10):
    """Fetch recent session summaries for a user."""
    return list(session_summaries_collection.find(
        {"user_id": user_id}
    ).sort("timestamp", -1).limit(limit))


def get_user_summaries(user_id: str):
    """Get all summaries for a user"""
    return list(session_summaries_collection.find({"user_id": user_id}))


def get_user_master_summary(user_id: str):
    """Get aggregated master summary for a user (if you want to maintain one doc per user)"""
    return session_summaries_collection.find_one({"user_id": user_id, "is_master": True})


def update_user_master_summary(user_id: str, updated_text: str):
    """Update or create master summary for user"""
    session_summaries_collection.update_one(
        {"user_id": user_id, "is_master": True},
        {"$set": {
            "summary_text": updated_text,
            "updated_at": datetime.utcnow()
        }},
        upsert=True
    )
def get_chats(session_id, limit=10):
    return list(chats_collection.find({"session_id": session_id}).sort("timestamp", -1).limit(limit))[::-1]

def create_user_master_summary(user_id: str, summary_text: str):
    """
    Create a new master summary document for a user.
    """
    from .database import db

    summaries_collection = db["master_summaries"]
    new_summary = {
        "user_id": user_id,
        "summary_text": summary_text,
        "timestamp": datetime.utcnow()
    }

    summaries_collection.insert_one(new_summary)
    return new_summary
