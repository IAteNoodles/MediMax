<div align="center">

# MediMax

**AI-Powered Healthcare Management System**

[![Python](https://img.shields.io/badge/Python-3.12%2B-3c873a?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61dafb?style=flat-square&logo=react&logoColor=white)](https://react.dev)
[![Neo4j](https://img.shields.io/badge/Neo4j-4581C3?style=flat-square&logo=neo4j&logoColor=white)](https://neo4j.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-1C3C5C?style=flat-square&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

[Overview](#overview) • [Architecture](#architecture) • [Components](#components) • [Getting Started](#getting-started) • [API Overview](#api-overview) • [Project Structure](#project-structure)

</div>

## Overview

MediMax is a modular healthcare intelligence platform that combines patient data management, multi-agent AI orchestration, ML-driven risk prediction, and a knowledge graph — all behind a modern React dashboard. It enables clinicians to manage patient records, run AI-powered medical assessments, predict cardiovascular and diabetes risk, and explore complex medical relationships through a Neo4j knowledge graph.

> [!TIP]
> MediMax is designed as a microservices ecosystem. Each service can run independently, making it easy to develop, deploy, and scale individual components.

### Key Features

- **Patient Data Management** — Full CRUD for patients, appointments, medications, lab reports, and symptoms via a REST API backed by MariaDB.
- **Multi-Agent AI Orchestration** — LangGraph-based agent system that analyzes unstructured patient data, selects appropriate ML models, and generates structured medical assessments using Groq LLMs and MedGemma.
- **ML Risk Prediction** — Dedicated XGBoost models for cardiovascular and diabetes risk scoring, served as independent FastAPI microservices with SHAP explainability.
- **Knowledge Graph** — A Neo4j graph dynamically synced from relational data, enabling relationship queries across patients, symptoms, conditions, and medications.
- **Chat & RAG** — LangChain-powered chat agent that uses MCP tool server for database queries and model inference, plus a RAG pipeline over medical documents using FAISS and Gemini.
- **Modern Dashboard** — React 19 SPA with Tailwind CSS 4, Framer Motion animations, and a dedicated Agentic Interface for AI interactions.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                    Frontend (React 19 + Vite)                     │
│                      localhost:5173                               │
└──────┬──────────────┬──────────────────┬─────────────────────────┘
       │              │                  │
       ▼              ▼                  ▼
┌────────────┐ ┌──────────────┐ ┌──────────────────┐
│ Backend    │ │ Agent API    │ │ Chat API         │
│ FastAPI    │ │ (LangGraph)  │ │ (LangChain)      │
│ port 8821  │ │ port 8001    │ │ port 8000        │
└─────┬──────┘ └──────┬───────┘ └────────┬─────────┘
      │               │                  │
      │               │ Groq LLM         │ Gemini LLM
      │               │ MedGemma         │ MCP Tools
      ▼               ▼                  ▼
┌──────────┐ ┌──────────────┐ ┌──────────────────┐
│ MariaDB  │ │ MCP Client   │◄┤ MCP Server       │
│ (Patient │ │ (tool calls) │ │ port 8005         │
│  Data)   │ └──────┬───────┘ └────────┬─────────┘
└──────────┘        │                  │
                    ▼                  ▼
             ┌────────────┐   ┌──────────────────┐
             │  Neo4j     │   │ ML Models        │
             │ (Knowledge │   │ Cardio :5002     │
             │  Graph)    │   │ Diabetes :5003   │
             └────────────┘   └──────────────────┘
                    ▲
                    │
             ┌──────┴──────┐
             │  RAG Engine │
             │ (FAISS +    │
             │  Gemini)    │
             └─────────────┘
```

The system is composed of loosely coupled services that communicate via HTTP:

| Service | Role | Framework | Port |
|---|---|---|---|
| **Backend API** | Patient CRUD, data hub, proxy | FastAPI | 8821 |
| **Agent API** | Multi-agent medical assessment | LangGraph + Groq | 8001 |
| **Chat API** | Natural language query agent | LangChain + Gemini | 8000 |
| **MCP Server** | Tool server (DB, ML, graph) | FastMCP | 8005 |
| **Cardio Model** | Cardiovascular risk prediction | FastAPI + XGBoost | 5002 |
| **Diabetes Model** | Diabetes risk prediction | FastAPI + XGBoost | 5003 |
| **Frontend** | Clinician dashboard | React 19 + Vite | 5173 |

## Components

### Backend API (`backend/abhishek`)

The primary REST API layer — a FastAPI server managing all CRUD operations against MariaDB. Handles patient profiles, medical history, appointments, medications, lab reports, and symptoms. Acts as a proxy between the frontend, the agent system, and the knowledge graph. Exposes 28+ endpoints.

- **Framework:** FastAPI
- **Database:** MariaDB/MySQL (via pymysql)
- **Key endpoints:** Patient CRUD, medical history, appointments, medications, lab reports, agent assessment forwarding

### AI Tooling & Chat (`backend/noodles`)

Two complementary services:

- **Chat API** — A LangChain agent using Gemini 1.5 Flash that dynamically discovers tools from the MCP server and responds to natural language queries.
- **MCP Server** — A FastMCP server exposing tools for Cypher queries, ML model inference, patient data retrieval, and knowledge graph construction.

### Multi-Agent System (`agents/anugrah`)

A LangGraph-based orchestration layer using Groq (llama-3.1-8b-instant) for intelligent routing. The **MainAgent** decides whether to collect more data, run predictions, or generate a report. The **RouterAgent** selects the appropriate ML model. MedGemma generates natural language medical reports. Exposed via FastAPI (api_server.py).

### ML Models (`models/AI`)

Two independent XGBoost-based prediction services, each with its own FastAPI server and Dockerfile:

- **Cardiovascular** — Heart disease risk prediction with SHAP explanations (port 5002)
- **Diabetes** — Diabetes risk prediction with SHAP explanations (port 5003)

### Frontend (`frontend/anugrah`)

A React 19 single-page application built with Vite 7, Tailwind CSS 4, and Framer Motion. Features include a patient dashboard, detail views, appointment management, and a dedicated **Agentic Interface** for interacting with the AI agents. Routing via react-router-dom v7.

### Knowledge Graph

A Neo4j graph database dynamically constructed from MariaDB data. Nodes represent Patients, Symptoms, Conditions, Medications, Encounters, and LabResults. Relationships (`HAS_SYMPTOM`, `TAKES_MEDICATION`, `HAS_CONDITION`, `MAY_INDICATE`) enable complex multi-hop queries.

### RAG Engine (`sankalp`)

A Gemini-powered RAG pipeline over medical PDFs using FAISS for vector storage, plus a natural language-to-Cypher query translator for the Neo4j graph. Includes fallback and mock tiers for development.

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js 20+
- Docker (optional, for GPU-accelerated MedGemma)
- MariaDB/MySQL instance
- Neo4j instance (Aura or local)
- API keys: Groq, Google/Gemini

### Setup

1. **Clone the repository**

```bash
git clone https://github.com/IAteNoodles/MediMax.git
cd MediMax
```

2. **Configure environment**

Create a `.env` file in the project root:

```env
# Database
DB_HOST=localhost
DB_PORT=3306
DB_NAME=medimax
DB_USER=your_user
DB_PASSWORD=your_password

# Neo4j
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
AURA_USER=neo4j
AURA_PASSWORD=your_password

# LLM API Keys
GROQ_API_KEY=gsk_your_key
GOOGLE_API_KEY=your_key

# Service URLs
AGENTIC_ADDRESS=http://127.0.0.1:8000
BACKEND_ABHISHEK_URL=http://127.0.0.1:8821
MCP_SERVER_URL=http://127.0.0.1:8005
CARDIO_API_URL=http://127.0.0.1:5002
DIABETES_API_URL=http://127.0.0.1:5003
```

3. **Install Python dependencies**

```bash
pip install -r requirements.txt
```

### Running the Services

Start each service in a separate terminal (order matters):

```bash
# Terminal 1: Cardio ML model
cd models/AI/cardio && python cardiovascular_api.py

# Terminal 2: Diabetes ML model
cd models/AI/diabetes && python diabetes_api.py

# Terminal 3: MCP Tool Server
cd backend/noodles && python mcp_server.py

# Terminal 4: Main Backend API
cd backend/abhishek && python app.py

# Terminal 5: Agent API
cd agents/anugrah && python api_server.py

# Terminal 6: Frontend
cd frontend/anugrah && npm install && npm run dev
```

> [!NOTE]
> The ML model services must be running before the MCP server, as it discovers their tools on startup. The MCP server must be running before the Chat API and Agent API.

### Docker Deployment

```bash
# ML services have individual Docker Compose files
cd models/AI/cardio && docker compose up -d
cd models/AI/diabetes && docker compose up -d

# Root Compose runs MedGemma CAG with GPU, Redis, and Nginx
docker compose up -d
```

### Access the Platform

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8821 |
| Agent API | http://localhost:8001 |
| Chat API | http://localhost:8000 |
| MCP Server | http://localhost:8005 |
| Cardio API | http://localhost:5002 |
| Diabetes API | http://localhost:5003 |

## API Overview

### Backend API (`/backend/abhishek` — port 8821)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/db/get_all_patients` | List all patients |
| GET | `/db/get_complete_patient_profile/{id}` | Full patient profile |
| POST | `/db/new_patient` | Create patient |
| PUT | `/db/update_patient/{id}` | Update patient |
| DELETE | `/db/delete_patient/{id}` | Delete patient |
| POST | `/db/add_medical_history/{id}` | Add medical history |
| POST | `/db/add_appointment/{id}` | Schedule appointment |
| POST | `/db/add_medication/{id}` | Add medication |
| POST | `/db/add_lab_report/{id}` | Add lab report |
| POST | `/db/add_symptom` | Record symptom |
| POST | `/run_cypher_query` | Execute Cypher query |
| POST | `/assess` | Forward to agent system |
| GET | `/get_medical_history/{id}` | AI-summarized history |

### ML Model APIs

**Cardiovascular** (port 5002): `POST /predict` — accepts clinical features, returns risk score + SHAP explanation.

**Diabetes** (port 5003): `POST /predict` — accepts clinical features, returns risk score + SHAP explanation.

### Chat API (`/backend/noodles` — port 8000)

`POST /chat` — accepts natural language queries, returns LangChain agent response with tool-calling support.

## Project Structure

```
MediMax/
├── .env                          # Environment variables
├── docker-compose.yml            # MedGemma + Redis + Nginx
├── Dockerfile                    # MedGemma CAG (CUDA)
├── requirements.txt              # Global Python dependencies
├── requirements-prod.txt         # Production dependencies
│
├── backend/
│   ├── abhishek/                 # FastAPI patient data service
│   │   ├── app.py                # Main API (port 8821)
│   │   ├── app_backup.py         # Backup version
│   │   ├── app_updated.py        # Updated version
│   │   ├── mock.py / mock_data.json
│   │   ├── streamlit_app.py      # Test dashboard
│   │   └── README.md
│   │
│   └── noodles/                  # AI tooling & chat
│       ├── mcp_server.py         # FastMCP tool server (port 8005)
│       ├── chat_api.py           # LangChain agent (port 8000)
│       ├── robust_chat_api*.py   # Robust variants
│       ├── Dockerfile.*          # Containerized deployments
│       └── README.md
│
├── agents/
│   └── anugrah/                  # LangGraph multi-agent system
│       ├── api_server.py         # Agent API (port 8001)
│       ├── app.py                # Main agent app
│       ├── medimax/
│       │   ├── graph.py          # LangGraph state graph
│       │   ├── agents/           # MainAgent, RouterAgent
│       │   ├── llm/              # Groq client, MedGemma
│       │   ├── mcp/              # MCP client (tool calls)
│       │   ├── specs/            # Model specifications
│       │   └── util/             # Utilities
│       ├── tests/
│       └── README.md
│
├── frontend/
│   └── anugrah/                  # React 19 SPA
│       ├── src/components/       # 16 React components
│       ├── src/data/             # JSON mock data
│       ├── package.json
│       └── README.md
│
├── models/
│   └── AI/
│       ├── cardio/               # XGBoost cardiovascular model
│       │   ├── cardiovascular_api.py   # FastAPI service (port 5002)
│       │   ├── xgboost_model.pkl
│       │   └── docker-compose.yml
│       │
│       └── diabetes/             # XGBoost diabetes model
│           ├── diabetes_api.py         # FastAPI service (port 5003)
│           ├── diabetes_xgboost_model.pkl
│           ├── label_encoders.pkl
│           └── Dockerfile
│
├── database/                     # DB scripts & dashboards
│   ├── cypher.py                 # Cypher query generation
│   ├── prediction_dashboard.py   # Streamlit dashboard
│   ├── create_*.py               # Patient creation scripts
│   └── .gitkeep
│
├── docs/                         # Component documentation
│   ├── COMPONENT_AI_ML_MODELS.md
│   ├── COMPONENT_BACKEND_SERVICES.md
│   ├── COMPONENT_MULTI_AGENT_SYSTEM.md
│   ├── NEO4J_RELATIONSHIP_SCHEMA.md
│   ├── Database_Schema_README.md
│   └── MCP_SERVER_FIXES.md
│
├── sankalp/                      # RAG pipeline & Cypher generator
│   ├── fastapi_server.py
│   ├── chat.py / optimized_chat.py
│   └── requirements.txt
│
└── scripts/                      # Utilities
    └── export_medication_reasons.py
```

## Technology Stack

| Category | Technologies |
|---|---|
| **Backend** | Python 3.12, FastAPI, Flask, FastMCP |
| **Frontend** | React 19, Vite 7, Tailwind CSS 4, Framer Motion |
| **Databases** | MariaDB/MySQL, Neo4j, FAISS (vector) |
| **LLMs** | Groq (llama-3.1-8b), Gemini 1.5 Flash, MedGemma (Ollama) |
| **ML** | XGBoost, SHAP, scikit-learn |
| **Agent Frameworks** | LangGraph, LangChain, LangChain MCP Adapters |
| **Infrastructure** | Docker Compose, Nginx, Redis |

## Resources

- **Docs:** See the `docs/` directory for detailed component guides, database schemas, and Neo4j relationship models.
- **Backend Docs:** `backend/abhishek/README.md` and `backend/abhishek/API_DOCUMENTATION.md`
- **Agent Docs:** `agents/anugrah/README.md` and `agents/anugrah/API_DOCUMENTATION.md`
- **ML Model Docs:** Each model directory contains its own API documentation and README.
- **Neo4j Schema:** `docs/NEO4J_RELATIONSHIP_SCHEMA.md`
- **Database Schema:** `docs/Database_Schema_README.md`
