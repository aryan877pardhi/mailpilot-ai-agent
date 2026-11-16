
# MailPilot – Autonomous AI Customer Email Agent

MailPilot is an AI-powered customer support email automation system built using Python, LangGraph, Groq LLMs, RAG and PostgreSQL.

It analyzes incoming customer emails, identifies intent and urgency, extracts important information, routes requests to specialized AI agents and generates contextual replies with human approval.

## Key Features

- AI-powered email classification and priority detection
- Customer name, order ID and issue extraction
- Multi-agent orchestration using LangGraph
- Specialized agents for refunds, complaints, order tracking and technical support
- Retrieval-Augmented Generation (RAG) for policy-grounded responses
- Context-aware customer reply generation
- Human-in-the-loop approval and rejection
- PostgreSQL persistence and agent execution logs
- Gmail integration with duplicate-send protection
- Safe demo mode using synthetic customer emails

## Architecture

Customer Email
      |
      v
Email Classification
      |
      v
Supervisor Agent
      |
      v
Specialized AI Agents
      |
      v
RAG / Knowledge Retrieval
      |
      v
Response Generation
      |
      v
Human Approval
      |
      v
Approved Action

## Technology Stack

- Language: Python
- LLM: Groq
- Agent Framework: LangGraph
- LLM Framework: LangChain
- RAG: FAISS, Hugging Face Embeddings
- Backend: FastAPI
- Frontend: Streamlit
- Database: PostgreSQL
- ORM: SQLAlchemy
- Email Integration: Gmail API
- Reliability: Tenacity

## Demo Mode

MailPilot supports a safe demonstration mode.

When DEMO_MODE=true:
- Synthetic customer emails are loaded.
- Gmail access is blocked.
- Real email sending is disabled.
- AI processing and reply generation remain available.
- Human approvals are stored in PostgreSQL.

## Local Setup

1. Clone the repository.
2. Create a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create a .env file using .env.example.
5. Configure Groq API and PostgreSQL credentials.
6. Initialize the database:

   python -m app.database.init_db

7. Start the dashboard:

   streamlit run app/dashboard.py

## Environment Variables

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
DATABASE_URL=your_postgresql_connection_string
DEMO_MODE=true

## Security

- Secrets and OAuth credentials are excluded from Git.
- Gmail access is disabled in demo mode.
- Real email sending requires explicit human approval in local mode.
- Synthetic demo emails are used for public demonstrations.

## Project Status

Development version. The public demo is being prepared.

## Author

Aryan Pardhi

AI/ML Engineering | Generative AI | Agentic AI
