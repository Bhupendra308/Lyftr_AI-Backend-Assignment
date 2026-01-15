🚀 Lyftr AI – Backend Assignment

This project is a high-performance, FastAPI-based backend service developed as part of the Lyftr AI backend assignment. It serves as a secure webhook ingestion system, implementing robust message storage, querying capabilities, and structured logging.

🌟 Features

FastAPI Backend: Modern, fast (high-performance) web framework.

Secure Webhooks: HMAC SHA256 signature verification for incoming requests.

SQLite Storage: Reliable message storage with deduplication logic.

Advanced Querying: APIs supporting pagination and multi-criteria filtering.

Statistics Endpoint: Real-time message metrics.

Structured Logging: JSON-based logging with unique Request IDs for traceability.

Full Dockerization: Ready-to-use Docker and Docker Compose support.

Comprehensive Testing: Robust unit tests powered by Pytest.

🛠️ Requirements

Python: 3.10+

Containerization: Docker & Docker Compose

📁 Project Structure

.
├── app/
│   ├── main.py          # FastAPI application, routes, and middleware
│   ├── models.py        # SQLite initialization and schema
│   ├── storage.py       # CRUD and database operations
│   ├── logging_utils.py # JSON structured logger implementation
│   ├── metrics.py       # Metrics helpers for stats
│   └── config.py        # Environment and secret configuration
│
├── tests/
│   ├── test_webhook.py  # Signature and deduplication tests
│   ├── test_messages.py # Pagination and filtering tests
│   └── test_stats.py    # Statistics endpoint verification
│
├── Dockerfile           # Application container definition
├── docker-compose.yml   # Multi-container orchestration
├── Makefile             # Shortcut commands for development
└── README.md            # Project documentation


▶️ Getting Started

1. Running with Docker (Recommended)

This approach handles all dependencies automatically.

docker compose up --build


API URL: http://localhost:8000

Swagger UI: http://localhost:8000/docs

2. Running Locally (Without Docker)

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload


🧪 Testing

The project includes a full test suite to ensure reliability.

python -m pytest


🔐 Webhook Security

The /webhook endpoint is protected. It validates the authenticity of incoming requests using HMAC SHA256 signatures.

Auth Failure: Missing or invalid signatures result in a 401 Unauthorized.

Deduplication: The system automatically ignores messages that have already been processed.

📊 Available Endpoints

Method

Endpoint

Description

POST

/webhook

Ingest webhook messages (Secure)

GET

/messages

List and filter messages (with Pagination)

GET

/stats

View aggregate message statistics

GET

/docs

Interactive API documentation (Swagger)

✅ Project Status

✔️ Tests: All tests passing

✔️ Docker: Fully containerized

✔️ Evaluation: Ready for submission