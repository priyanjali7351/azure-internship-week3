# Week 3 — Azure Service Bus Document Processing

A FastAPI service that accepts document processing requests and queues them to Azure Service Bus for async processing. Built as part of the Azure internship project (Week 3).

## Architecture

```
Client  →  POST /submit  →  FastAPI (producer)  →  Azure Service Bus Queue  →  Consumer (worker)
```

- **FastAPI** exposes a REST endpoint to accept document jobs
- **Azure Service Bus** acts as the message broker
- **Producer** serialises the payload and sends it as a Service Bus message

## Project Structure

```
├── main.py            # FastAPI app — /health, /submit, / endpoints
├── producer.py        # Sends messages to Azure Service Bus
├── models.py          # Pydantic request/response models
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variable template (copy to .env)
└── .gitignore
```

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/priyanjali7351/azure-internship-week3.git
cd azure-internship-week3
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

#### `.env` structure

| Variable | Description |
|---|---|
| `SERVICE_BUS_CONNECTION_STR` | Full connection string from Azure Service Bus namespace |
| `SERVICE_BUS_QUEUE_NAME` | Name of the queue (e.g. `doc-processing`) |
| `AZURE_ENDPOINT` | Azure OpenAI resource endpoint URL |
| `AZURE_API_KEY` | Azure OpenAI API key |
| `AZURE_DEPLOYMENT` | Model deployment name (e.g. `gpt-4.1-mini`) |
| `AZURE_API_VERSION` | API version (e.g. `2025-01-01-preview`) |

### 5. Run the API

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Root — returns a welcome message |
| `GET` | `/health` | Health check |
| `POST` | `/submit` | Submit a document for processing |

### POST `/submit` — Request Body

```json
{
  "document_id": "doc-001",
  "content": "Your document text here...",
  "task": "summarize",
  "priority": "normal"
}
```

`task` options: `summarize`, `classify`, `extract`  
`priority` options: `normal`, `high`

### Response

```json
{
  "status": "accepted",
  "message_id": "uuid-string",
  "document_id": "doc-001"
}
```

## Requirements

- Python 3.9+
- Azure Service Bus namespace with a queue
- Azure OpenAI resource (optional — for downstream consumer)
