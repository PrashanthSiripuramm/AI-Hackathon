from fastapi import APIRouter
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services.chatbot_service import process_chat_query, get_suggested_questions

router = APIRouter(prefix="/api/chat", tags=["Chatbot"])

@router.post("", response_model=ChatResponse)
async def chat_with_assistant(request: ChatRequest):
    return process_chat_query(request.message)

@router.get("/suggested")
async def suggested_questions():
    return {"questions": get_suggested_questions()}
