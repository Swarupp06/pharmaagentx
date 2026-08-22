# 🏥 Pharma Agent AI — Backend

> **Hackathon-grade Multi-Agent Pharmacy Management System**
> Built with FastAPI · Groq LLaMA3 · Langfuse · SQLite · APScheduler

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Edit .env with your actual keys
GROQ_API_KEY=gsk_...
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
JWT_SECRET=your-secret-here
```

### 3. Run the Backend
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Run the Warehouse Mock (separate terminal)
```bash
python warehouse_mock/warehouse_api.py
```

### 5. Access API Docs
- Swagger UI: http://localhost:8000/docs
- ReDoc:       http://localhost:8000/redoc

---

## 🏗️ Architecture

```
User (text/voice)
       │
       ▼
  [Chat Route]  ──────────────── Langfuse Trace Start
       │
       ▼
[Conversation Agent]  ← Groq LLaMA3 (intent + entity extraction)
       │
       ▼
[Policy Agent]        ← Allergy check + Prescription check + Limits
       │
       ▼
[Inventory Agent]     ← Stock availability + Deduction + Reorder trigger
       │
       ▼
[Fulfillment Agent]   ← Order DB creation + Warehouse dispatch + Notifications
       │
       ▼
  Email + WhatsApp (Mock) / Warehouse Mock API
```

---

## 📁 Folder Structure

| Folder | Purpose |
|---|---|
| `app/models/` | SQLAlchemy ORM tables |
| `app/schemas/` | Pydantic validation models |
| `app/agents/` | Multi-agent pipeline |
| `app/services/` | Groq, Langfuse, Email, WhatsApp, Webhook |
| `app/routes/` | FastAPI endpoint definitions |
| `app/utils/` | Excel loader, stock seeder, calculators |
| `app/core/` | JWT security, Langfuse tracing |
| `warehouse_mock/` | Standalone warehouse simulation |
| `data/` | Excel seed data |

---

## 🤖 Agents

| Agent | Role | Hackathon Feature |
|---|---|---|
| `ConversationAgent` | LLM intent parsing | Conversational ordering, Voice |
| `PolicyAgent` | Safety enforcement | Allergy detection, Prescription check |
| `InventoryAgent` | Stock management | Real-world backend actions |
| `FulfillmentAgent` | Order + notifications | Email, WhatsApp, Warehouse |
| `PredictionAgent` | Daily refill analysis | Predictive intelligence |
| `Orchestrator` | Pipeline coordinator | Multi-agent architecture |

---

## 📊 Observability (Langfuse)

Every pipeline run creates:
- 1 **Trace** per patient message
- N **Spans** per agent (logged with input/output)
- LLM **Generations** with token counts

Access dashboard: https://cloud.langfuse.com

---

## 🔐 API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/register` | Patient registration |
| POST | `/api/auth/login` | JWT login |
| POST | `/api/chat/session` | Start chat session |
| POST | `/api/chat/session/{id}/message` | Send message (runs full pipeline) |
| GET | `/api/patient/orders` | View my orders |
| GET | `/api/patient/refill-predictions` | View AI predictions |
| POST | `/api/upload/prescription/{order_id}` | Upload prescription |
| POST | `/api/upload/allergy-doc` | Upload allergy document |
| GET | `/api/admin/orders` | Admin: all orders |
| POST | `/api/admin/run-predictions` | Trigger prediction agent |
| GET | `/api/admin/analytics/summary` | Dashboard stats |

---

## 🧪 Running Tests
```bash
pytest tests/ -v
```

---

*Built for HackFusion — Agentic AI Pharmacy Track*


## Medicine Data Source of Truth
- medicines.xlsx is the canonical catalog source.
- Excel stock_quantity maps to Medicine.stock.
- Excel equires_prescription maps to Medicine.prescription_required.
- Database represents runtime operational state.
- order_history.xlsx is historical order data.
- The system does not fabricate medicine stock/policy values.
