import json #converts python objects to json strings and vice versa
import uuid #generates unique id for messages
from azure.servicebus import ServiceBusClient, ServiceBusMessage
from dotenv import load_dotenv
import os

load_dotenv()

CONNECTION_STR = os.getenv("SERVICE_BUS_CONNECTION_STR")
QUEUE_NAME = os.getenv("SERVICE_BUS_QUEUE_NAME")

def send_to_queue(payload: dict) -> str:
    """Send a message to Service Bus and return the message ID."""
    message_id = str(uuid.uuid4()) #creates a unique ID

    #service bus client 
    with ServiceBusClient.from_connection_string(CONNECTION_STR) as client: 
        with client.get_queue_sender(QUEUE_NAME) as sender:
            message_body = json.dumps(payload)
            message = ServiceBusMessage(
                body=message_body,
                message_id=message_id,
                subject=payload.get("task", "process") 
            )
            sender.send_messages(message)

    return message_id