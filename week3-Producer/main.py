#fast api endpoint 
from fastapi import FastAPI, HTTPException
from models import DocumentRequest, SubmitResponse
from producer import send_to_queue
import logging

app = FastAPI(title="Document Processing Producer") #fastApi instance
logger = logging.getLogger(__name__) #creates a logger for the module

import os

print(os.getenv("SERVICE_BUS_CONNECTION_STRING"))

@app.get("/health")  #health chk endpt
def health_check():
    return {"status": "ok"}

@app.post("/submit", response_model=SubmitResponse) #response model is expected op format of the endpoint
def submit_document(request: DocumentRequest): 
    """Accept a document and push it to Service Bus queue."""
    try: 
        payload = {  #plain dictionary to be sent to the queue
            "document_id": request.document_id,
            "content": request.content,
            "task": request.task,
            "priority": request.priority
        }

        message_id = send_to_queue(payload)

        logger.info(f"Submitted document {request.document_id} with message {message_id}") #logs the submission of the document with its ID and the message ID returned from the queue

        return SubmitResponse(
            status="accepted",
            message_id=message_id,
            document_id=request.document_id
        )

    except Exception as e: 
        logger.error(f"Failed to submit document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/") #root endpt 
def root():
    return {"message": "Document Processing API. POST to /submit"}