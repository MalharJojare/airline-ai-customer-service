from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from .config import settings
from .database import Base, engine, get_db
from .models import Conversation, Message
from .schemas import ConversationCreate, ConversationOut, MessageOut, ChatRequest, ChatResponse
from .ai_service import generate_reply

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Airline AI Customer Service API", version="1.0.0", description="Demo airline customer-service assistant API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc


@app.get("/api/conversations", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db)):
    return db.query(Conversation).order_by(Conversation.created_at.desc()).limit(50).all()


@app.post("/api/conversations", response_model=ConversationOut)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db)):
    item = Conversation(title=payload.title)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/api/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(conversation_id: int, db: Session = Depends(get_db)):
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return db.query(Message).filter_by(conversation_id=conversation_id).order_by(Message.created_at.asc()).all()


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    conversation = db.get(Conversation, payload.conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    user_message = Message(conversation_id=conversation.id, role="user", content=payload.message)
    db.add(user_message)
    db.commit()

    history_rows = db.query(Message).filter_by(conversation_id=conversation.id).order_by(Message.created_at.asc()).all()
    history = [{"role": row.role, "content": row.content} for row in history_rows]
    try:
        reply, tools_used = generate_reply(db, history)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="The AI service could not complete the request. Check backend logs and your OpenAI configuration.") from exc

    db.add(Message(conversation_id=conversation.id, role="assistant", content=reply))
    if conversation.title == "New conversation":
        conversation.title = payload.message[:60]
    db.commit()
    return ChatResponse(conversation_id=conversation.id, reply=reply, tools_used=tools_used)
