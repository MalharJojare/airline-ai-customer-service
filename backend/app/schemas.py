from datetime import datetime
from pydantic import BaseModel, Field


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", max_length=160)


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    conversation_id: int
    message: str = Field(min_length=1, max_length=6000)


class ChatResponse(BaseModel):
    conversation_id: int
    reply: str
    tools_used: list[str] = []
