# Week 3 — Azure Service Bus + Azure Functions + OpenAI

An event-driven document processing pipeline built on Azure. Documents are submitted via a FastAPI REST API, queued in Azure Service Bus, and processed asynchronously by an Azure Function that calls Azure OpenAI.

## Architecture

```
Client
  │
  ▼
POST /submit
  │
  ▼
FastAPI Producer (week3-Producer)
  │  serialises payload, sends to queue
  ▼
Azure Service Bus Queue  (doc-processing)
  │  triggers on new message
  ▼
Azure Function Consumer (week3-function)
  │  calls Azure OpenAI
  ▼
Structured logs → Application Insights
```

## Project Structure

```
├── week3-Producer/          # FastAPI app — accepts jobs and enqueues them
│   ├── main.py              # REST endpoints: /, /health, /submit
│   ├── producer.py          # Sends messages to Azure Service Bus
│   ├── models.py            # Pydantic request/response models
│   ├── requirements.txt
│   ├── .env.example         # Environment variable template
│   └── README.md
│
└── week3-function/          # Azure Function — Service Bus trigger consumer
    ├── function_app.py      # QueueProcessor: reads queue, calls OpenAI
    ├── host.json            # Function host config
    ├── local.settings.example.json   # Local settings template
    └── requirements.txt
```

## Supported Tasks

| Task | Description |
|---|---|
| `summarize` | Summarise the document in 2–3 sentences |
| `classify` | Classify into tech / business / health / other |
| `extract` | Extract key entities (people, places, dates) |

## Quick Start

### Producer (FastAPI)

```bash
cd week3-Producer
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # fill in your values
uvicorn main:app --reload
```

API available at `http://localhost:8000`.

#### Submit a document

```bash
curl -X POST http://localhost:8000/submit \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "doc-001",
    "content": "Azure Service Bus is a fully managed enterprise message broker...",
    "task": "summarize",
    "priority": "normal"
  }'
```

### Consumer (Azure Function)

```bash
cd week3-function
pip install -r requirements.txt
cp local.settings.example.json local.settings.json  # fill in your values
func start
```

## Configuration

### Producer — `.env`

| Variable | Description |
|---|---|
| `SERVICE_BUS_CONNECTION_STR` | Azure Service Bus namespace connection string |
| `SERVICE_BUS_QUEUE_NAME` | Queue name (e.g. `doc-processing`) |
| `AZURE_ENDPOINT` | Azure OpenAI resource endpoint |
| `AZURE_API_KEY` | Azure OpenAI API key |
| `AZURE_DEPLOYMENT` | Model deployment name (e.g. `gpt-4.1-mini`) |
| `AZURE_API_VERSION` | API version (e.g. `2025-01-01-preview`) |

### Consumer — `local.settings.json`

| Variable | Description |
|---|---|
| `ServiceBusConnection` | Azure Service Bus connection string |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI resource endpoint |
| `AZURE_OPENAI_KEY` | Azure OpenAI API key |
| `AZURE_OPENAI_DEPLOYMENT` | Model deployment name |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | Application Insights connection string |

## Requirements

- Python 3.9+
- Azure CLI / Azure Functions Core Tools
- Azure Service Bus namespace with a `doc-processing` queue
- Azure OpenAI resource with a deployed model
- (Optional) Azure Application Insights for observability
