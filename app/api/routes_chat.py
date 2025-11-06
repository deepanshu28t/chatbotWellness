from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
import os
import uuid
import json
from bson import ObjectId
from typing import Dict, List
from openai import OpenAI
from dotenv import load_dotenv
from ..utils.jwt_handler import verify_token
from ..db import crud
from ..models.schemas import ChatRequest, ChatResponse
from ..db.database import chats_collection,sessions_collection
load_dotenv()
from pydantic import BaseModel

class ModeRequest(BaseModel):
    mode: str

router = APIRouter(prefix="/chat", tags=["chat"])
http_bearer = HTTPBearer()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
user_sessions: Dict[str, Dict] = {}


# @router.post("/startchat", response_model=ChatResponse)
# def start_chat(request: ChatRequest, credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
#     """
#     Start or continue a chat session.
#     - Verifies user via Auth Service token
#     - Checks free session limit (3)
#     - Enforces subscription validity
#     """
#
#     payload = verify_token(credentials.credentials)
#     if not payload:
#         raise HTTPException(status_code=401, detail="Invalid or expired token")
#
#     user_id = payload.get("sub")
#     if not user_id:
#         raise HTTPException(status_code=401, detail="Invalid token payload")
#
#     # Extract subscription info from token if exists
#     subscription_data = payload.get("subscription", {})
#     subscription_plan = subscription_data.get("plan")
#     subscription_valid_till = subscription_data.get("valid_till")
#
#     user_sessions_count = sessions_collection.count_documents({"user_id": user_id})
#     if user_sessions_count >= 3:
#         if not subscription_plan:
#             raise HTTPException(
#                 status_code=402,
#                 detail="Please subscribe to continue chatting. Free limit (3 sessions) reached."
#             )
#
#         try:
#             expiry_date = datetime.fromisoformat(subscription_valid_till.replace("Z", "+00:00"))
#             if expiry_date < datetime.now(timezone.utc):
#                 raise HTTPException(
#                     status_code=402,
#                     detail="Your subscription has expired. Please renew to continue chatting."
#                 )
#         except Exception:
#             raise HTTPException(
#                 status_code=402,
#                 detail="Invalid subscription data. Please renew your plan."
#             )
#
#     session_data = sessions_collection.find_one({"user_id": user_id, "active": True})
#
#     if not session_data:
#         session_id = str(uuid.uuid4())
#         crud.create_session(user_id, session_id, mode="therapist")
#         session = {
#             "session_id": session_id,
#             "mode": "therapist",
#             "messages": [],
#             "moods": []
#         }
#     else:
#         session = session_data
#
#
#     try:
#         lang_prompt = f"Detect the language of this text and respond only with ISO 639-1 code: '{request.message}'"
#         lang_resp = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "You are a language detector."},
#                 {"role": "user", "content": lang_prompt}
#             ]
#         )
#         lang_code = lang_resp.choices[0].message.content.strip()
#     except Exception:
#         lang_code = "en"
#
#     language_instruction = f"Always reply in the same language as the user ({lang_code})."
#     intent_prompt = (
#         "Classify the following message into one of two categories:\n"
#         "1. 'mental_wellness_related' - if it relates to emotions, stress, anxiety, relationships, sadness, happiness, or well-being.\n"
#         "2. 'general_or_irrelevant' - if it’s about unrelated topics like politics, sports, technology, celebrities, etc.\n\n"
#         f"Message: '{request.message}'\n"
#         "Respond only with one word: mental_wellness_related or general_or_irrelevant."
#     )
#
#     try:
#         intent_resp = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "You are a message classifier."},
#                 {"role": "user", "content": intent_prompt}
#             ]
#         )
#         intent_label = intent_resp.choices[0].message.content.strip().lower()
#     except Exception:
#         intent_label = "mental_wellness_related"
#
#     if intent_label != "mental_wellness_related":
#         mode = session.get("mode", "therapist").lower()
#
#         if lang_code == "hi":
#             if mode == "therapist":
#                 polite_reply = (
#                     "मैं यहाँ आपकी भावनाओं और मानसिक स्वास्थ्य के बारे में बात करने के लिए हूँ। "
#                     "कृपया उसी विषय पर ध्यान दें ताकि मैं आपकी बेहतर मदद कर सकूँ।"
#                 )
#             else:  # friend mode in Hindi
#                 polite_reply = (
#                     "अरे भाई! ये क्या पूछ रहा है तू 😅 मैं यहाँ तेरे mental wellness में मदद करने के लिए हूँ, "
#                     "चल कुछ दिल की बात बता, वही बात करें जिससे थोड़ा हल्का महसूस हो। ❤️"
#                 )
#         else:
#             if mode == "therapist":
#                 polite_reply = (
#                     "I'm here to talk about your thoughts, emotions, or mental wellness. "
#                     "Let's focus on that so I can truly help you in a meaningful way."
#                 )
#             else:  # friend mode in English
#                 polite_reply = (
#                     "Bhai! What are you asking, man? 😅 I'm here to talk about your mental wellness, "
#                     "not random stuff like that! Tell me what's actually bothering you ❤️"
#                 )
#
#         # Return directly instead of continuing to GPT
#         return ChatResponse(
#             reply=polite_reply,
#             mood="neutral",
#             session_id=session["session_id"]
#         )
#
#     master_summary = crud.get_user_master_summary(user_id)
#     if master_summary:
#         memory_prompt = f"User has previous conversations summarized as: {master_summary['summary_text']}"
#     else:
#         memory_prompt = "This is the user's first conversation. No past context available."
#
#     past_summaries = crud.get_user_session_summaries(user_id, limit=5)
#     if past_summaries:
#         recent_context = "Here are the last few session summaries:\n" + "\n".join(
#             [f"- {s.get('summary_text', '')}" for s in past_summaries]
#         )
#     else:
#         recent_context = "No recent sessions available."
#
#     if session["mode"] == "therapist":
#         system_prompt = (
#             f"You are a professional therapist 👨‍⚕️. "
#             f"{language_instruction} {memory_prompt} {recent_context} "
#             "Tone: formal, empathetic, supportive. Max 2 short paragraphs."
#         )
#     elif session["mode"] == "friend":
#         system_prompt = (
#             f"You are the user's closest friend 😄. "
#             f"{language_instruction} {memory_prompt} {recent_context} "
#             "Tone: casual, warm, funny, supportive. Max 2 short paragraphs."
#         )
#     else:
#         system_prompt = f"You are a helpful assistant. {language_instruction} {memory_prompt} {recent_context}"
#
#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": system_prompt},
#             {"role": "user", "content": request.message}
#         ]
#     )
#     gpt_reply = response.choices[0].message.content.strip()
#
#     mood_analysis = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": (
#                 "You are an emotion classifier. Classify the user's message into "
#                 "[happy, sad, angry, frustrated, stressed, anxious, relaxed, neutral, excited]. "
#                 "Respond in JSON with keys 'mood' and 'score' (1-10)."
#             )},
#             {"role": "user", "content": request.message}
#         ]
#     )
#     try:
#         mood_json = json.loads(mood_analysis.choices[0].message.content.strip())
#         mood = mood_json.get("mood", "neutral")
#         mood_score = mood_json.get("score", 5)
#     except Exception:
#         mood = "neutral"
#         mood_score = 5
#
#     crud.save_chat(
#         user_id=user_id,
#         user_message=request.message,
#         bot_reply=gpt_reply,
#         mood=mood,
#         mood_score=mood_score,
#         session_id=session["session_id"],
#         mode=session["mode"]
#     )
#
#     return ChatResponse(
#         reply=gpt_reply,
#         mood=mood,
#         session_id=session["session_id"]
#     )

@router.post("/startchat", response_model=ChatResponse)
def start_chat(request: ChatRequest, credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
    """
    Intelligent Chat Start/Continue API:
    - Uses interactive therapist/friend responses
    - Starts chat with a friendly first message
    - Keeps replies short and natural
    - Enforces free session and subscription policy
    """

    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    subscription_data = payload.get("subscription", {})
    subscription_plan = subscription_data.get("plan")
    subscription_valid_till = subscription_data.get("valid_till")

    user_sessions_count = sessions_collection.count_documents({"user_id": user_id})
    if user_sessions_count >= 3:
        if not subscription_plan:
            raise HTTPException(
                status_code=402,
                detail="Please subscribe to continue chatting. Free limit (3 sessions) reached."
            )

        try:
            expiry_date = datetime.fromisoformat(subscription_valid_till.replace("Z", "+00:00"))
            if expiry_date < datetime.now(timezone.utc):
                raise HTTPException(
                    status_code=402,
                    detail="Your subscription has expired. Please renew to continue chatting."
                )
        except Exception:
            raise HTTPException(
                status_code=402,
                detail="Invalid subscription data. Please renew your plan."
            )

    session_data = sessions_collection.find_one({"user_id": user_id, "active": True})
    if not session_data:
        session_id = str(uuid.uuid4())
        crud.create_session(user_id, session_id, mode="therapist")
        session = {"session_id": session_id, "mode": "therapist", "messages": [], "moods": []}

        # 🗣️ First message from therapist
        first_message = (
            "Hello! I’m here to listen and support you. How have you been feeling lately?"
        )
        return ChatResponse(reply=first_message, mood="neutral", session_id=session_id)

    else:
        session = session_data

    try:
        lang_prompt = f"Detect the language of this text and respond only with ISO 639-1 code: '{request.message}'"
        lang_resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a language detector."},
                {"role": "user", "content": lang_prompt}
            ]
        )
        lang_code = lang_resp.choices[0].message.content.strip().lower()
    except Exception:
        lang_code = "en"

    if lang_code in ["ur", "ar"] and any(
        word in request.message.lower() for word in ["hai", "nahi", "kya", "tha", "mera", "tum", "raha"]
    ):
        lang_code = "hi"

    language_instruction = f"Always reply in the same language as the user ({lang_code})."
    master_summary = crud.get_user_master_summary(user_id)
    if master_summary:
        memory_prompt = f"User has previous conversations summarized as: {master_summary['summary_text']}"
    else:
        memory_prompt = "This is the user's first conversation. No past context available."

    past_summaries = crud.get_user_session_summaries(user_id, limit=5)
    if past_summaries:
        recent_context = "Here are the last few session summaries:\n" + "\n".join(
            [f"- {s.get('summary_text', '')}" for s in past_summaries]
        )
    else:
        recent_context = "No recent sessions available."
    past_chats = crud.get_chats(session["session_id"], limit=10)

    if past_chats:
        chat_history_context = "\n".join(
            [f"User: {c['user_message']}\nBot: {c['bot_reply']}" for c in past_chats]
        )
        recent_context += f"\nHere’s the ongoing conversation context:\n{chat_history_context}"
    else:
        recent_context += "\nNo recent chat context available."
    if session["mode"] == "therapist":
        tone_instruction = (
            "You are a professional therapist 👨‍⚕️. Be warm, calm, empathetic, and thoughtful. "
            "Keep responses short (2–4 sentences). Sometimes ask one gentle follow-up question "
            "to encourage reflection — but only if natural."
        )
    else:
        tone_instruction = (
            "You are the user’s closest friend 😄. Speak casually, use light humor when appropriate, "
            "and show emotional support. Keep replies short (2–4 sentences). Ask a friendly follow-up question "
            "only if it fits naturally."
        )

    system_prompt = (
        f"{tone_instruction}\n{language_instruction}\n{memory_prompt}\n{recent_context}\n"
        "Your goal: keep the conversation interactive and emotionally supportive, "
        "not robotic or one-sided."
    )


    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.message}
        ]
    )
    gpt_reply = response.choices[0].message.content.strip()
    mood_analysis = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": (
                "You are an emotion classifier. Classify the user's message into "
                "[happy, sad, angry, frustrated, stressed, anxious, relaxed, neutral, excited]. "
                "Respond in JSON with keys 'mood' and 'score' (1-10)."
            )},
            {"role": "user", "content": request.message}
        ]
    )

    try:
        mood_json = json.loads(mood_analysis.choices[0].message.content.strip())
        mood = mood_json.get("mood", "neutral")
        mood_score = mood_json.get("score", 5)
    except Exception:
        mood = "neutral"
        mood_score = 5

    crud.save_chat(
        user_id=user_id,
        user_message=request.message,
        bot_reply=gpt_reply,
        mood=mood,
        mood_score=mood_score,
        session_id=session["session_id"],
        mode=session["mode"]
    )

    return ChatResponse(reply=gpt_reply, mood=mood, session_id=session["session_id"])

class ModeRequest(BaseModel):
    session_id: str
    mode: str

@router.post("/setMode")
def set_mode(request: ModeRequest, credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    # Find the session
    session_data = sessions_collection.find_one({"user_id": user_id, "session_id": request.session_id, "active": True})
    if not session_data:
        raise HTTPException(status_code=404, detail="Active session not found")

    # Update mode in DB
    sessions_collection.update_one(
        {"user_id": user_id, "session_id": request.session_id},
        {"$set": {"mode": request.mode.lower()}}
    )

    return {
        "message": f"Mode switched to {request.mode.lower()} for session {request.session_id}"
    }

@router.get("/getMode")
def get_mode(credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    session = sessions_collection.find_one({"user_id": user_id, "active": True})
    if not session:
        raise HTTPException(status_code=400, detail="No active chat session")

    return {"mode": session.get("mode", "therapist")}


def serialize_doc(doc: dict):
    def convert(value):
        if isinstance(value, dict):
            return {k: convert(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [convert(v) for v in value]
        elif isinstance(value, datetime):
            return value.isoformat()  # Convert datetime to ISO string
        elif isinstance(value, ObjectId):
            return str(value)  # Convert ObjectId to string
        else:
            return value
    return convert(doc)


class EndChatRequest(BaseModel):
    session_id: str


@router.post("/endChat")
def end_chat(request: EndChatRequest, credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
    """
    Ends a chat session:
    - Summarizes the session in 1–2 lines
    - Updates the user's master summary (condensed to ~3–4 lines)
    - Marks the session as inactive
    """

    # --- 1. Validate Token ---
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    session_id = request.session_id

    # --- 2. Check Active Session ---
    session_data = sessions_collection.find_one({"user_id": user_id, "session_id": session_id, "active": True})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found or already ended")

    chats = crud.get_chats(session_id)
    if not chats:
        raise HTTPException(status_code=404, detail="No chats found for this session")

    # --- 3. Extract Mood and Conversation ---
    start_mood = {"label": chats[0]["mood"], "score": chats[0]["mood_score"]}
    end_mood = {"label": chats[-1]["mood"], "score": chats[-1]["mood_score"]}
    all_moods = [{"label": c["mood"], "score": c["mood_score"]} for c in chats]

    chat_text = "\n".join([f"User: {c['user_message']}\nBot: {c['bot_reply']}" for c in chats])

    # --- 4. Create Short Session Summary (1–2 lines) ---
    summary_prompt = f"Summarize this conversation in 1–2 sentences focusing on emotions and main themes:\n{chat_text}"
    try:
        summary_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a concise summarizer of therapy conversations."},
                {"role": "user", "content": summary_prompt}
            ]
        )
        session_summary_text = summary_response.choices[0].message.content.strip()
    except Exception:
        session_summary_text = "User had a meaningful conversation about their emotions and personal experiences."

    summary = {
        "user_id": user_id,
        "session_id": session_id,
        "start_mood": start_mood,
        "end_mood": end_mood,
        "all_moods": all_moods,
        "messages": [{"user": c["user_message"], "bot": c["bot_reply"]} for c in chats],
        "summary_text": session_summary_text,
        "timestamp": datetime.utcnow()
    }
    crud.save_session_summary(summary)

    # --- 6. Compact Master Summary (3–4 lines) ---
    master_summary = crud.get_user_master_summary(user_id)

    if master_summary:
        combined_summary = f"{master_summary['summary_text']}\n\nNew session summary:\n{session_summary_text}"
    else:
        combined_summary = session_summary_text

    condense_prompt = f"""
    Please summarize the following user's conversation history in **no more than 3–4 lines**.
    Capture key emotional patterns, recurring themes, and any progress.
    Avoid repetition or unnecessary details.

    Conversation history:
    {combined_summary}
    """

    try:
        condensation = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert at summarizing user therapy progress concisely."},
                {"role": "user", "content": condense_prompt}
            ]
        )
        compact_summary = condensation.choices[0].message.content.strip()
        compact_summary = compact_summary[:600]  # Ensure it's short
    except Exception:
        compact_summary = combined_summary[:600]

    # --- 7. Save Updated Master Summary ---
    if master_summary:
        crud.update_user_master_summary(user_id, compact_summary)
    else:
        crud.create_user_master_summary(user_id, compact_summary)

    # --- 8. End Session ---
    crud.end_session(user_id, session_id)

    # --- 9. Response ---
    return JSONResponse(content={
        "message": "Chat session ended and saved successfully.",
        "session_summary": serialize_doc(summary),
        "master_summary": compact_summary
    })

class ChatHistoryRequest(BaseModel):
    user_id: str
# @router.post("/chatHistory")
# async def chat_history(request: ChatHistoryRequest):
#     try:
#         # Fetch all session summaries sorted by timestamp (latest first)
#         sessions = crud.get_user_session_summaries_history(user_id=request.user_id)
#
#         if not sessions:
#             return JSONResponse(content={"message": "No chat history found"}, status_code=404)
#
#         # Format sessions for response
#         history = []
#         for s in sessions:
#             history.append({
#                 "session_id": s.get("session_id", ""),
#                 "summary": s.get("summary_text", ""),
#                 "timestamp": (
#                     s.get("timestamp").isoformat()
#                     if isinstance(s.get("timestamp"), datetime)
#                     else str(s.get("timestamp"))
#                 )
#             })
#
#         return JSONResponse(content={
#             "message": "Chat history retrieved successfully",
#             "history": history
#         })
#
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
@router.post("/chatHistory")
async def chat_history(request: ChatHistoryRequest):
    try:
        sessions = crud.get_user_summaries(user_id=request.user_id)

        if not sessions:
            return JSONResponse(content={"message": "No chat history found"}, status_code=404)

        history = []
        for s in sessions:
            history.append({
                "session_id": s.get("session_id", ""),
                "summary_text": s.get("summary_text", ""),   # always use summary_text
                "timestamp": (
                    s.get("timestamp").isoformat()
                    if isinstance(s.get("timestamp"), datetime)
                    else str(s.get("timestamp"))
                )
            })

        return JSONResponse(content={
            "message": "Chat history retrieved successfully",
            "history": history
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
