import azure.functions as func
import json
import logging
import os
from openai import AzureOpenAI
from datetime import datetime, UTC
import logging

app = func.FunctionApp() #creating the azure fun instance

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-06-01"

)

DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")



@app.service_bus_queue_trigger(arg_name="msg", queue_name="doc-processing", connection="ServiceBusConnection")
def QueueProcessor(msg: func.ServiceBusMessage):
    """ Process a message from the Service Bus queue."""

    #parsing the message body and converting it to json format
    message_body = msg.get_body().decode('utf-8') #msg comes in binary format which is 1st converted to string and then decoded to utf-8 format and then made into json format
    payload = json.loads(message_body) 

    document_id = payload.get("document_id", "unknown")
    content = payload.get("content", "")
    task = payload.get("task", "summarize")

    logging.info(f"Processing document ID: {document_id} with task: {task}")
    logging.warning("APP_INSIGHTS_TEST")

    try:

        #build prompt 
        prompts = {
            "summarize": f"Summarize the following text in 2-3 sentences:\n\n{content}",
            "classify":  f"Classify this text into a category (tech, business, health, other):\n\n{content}",
            "extract":   f"Extract key entities (people, places, dates) from:\n\n{content}"
        }

        prompt = prompts.get(task, prompts["summarize"])


        #raise Exception("DLQ TEST")


        response = client.chat.completions.create(
            model=DEPLOYMENT,
             messages=[
                {"role": "system", "content": "You are a document processing assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300
        )
        result = response.choices[0].message.content

        #structured log so that application insights can easily parse it and we can create dashboards and alerts based on it
        logging.info(json.dumps({
            "event": "document_processed",
            "document_id": document_id,
            "task": task,
            "result_length": len(result),
            "tokens_used": response.usage.total_tokens,
            "timestamp": datetime.now(UTC).isoformat()
        }))

        logging.info(f"Result for {document_id}: {result[:100]}...")

    except Exception as e:
        logging.exception(json.dumps({
            "event": "processing_error",
            "document_id": document_id,
            "error": str(e),
            "timestamp": datetime.now(UTC).isoformat()
        }))

        raise 