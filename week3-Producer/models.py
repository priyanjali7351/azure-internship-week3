from pydantic import BaseModel
from typing import Optional

class DocumentRequest(BaseModel):
    document_id: str
    content: str
    task: str = "summarize"  # summarize, classify, extract
    priority: Optional[str] = "normal"

class SubmitResponse(BaseModel):
    status: str
    message_id: str
    document_id: str