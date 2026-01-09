# AI Print Estimator - Complete Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Component Breakdown](#component-breakdown)
4. [Installation & Setup](#installation--setup)
5. [Running the Application](#running-the-application)
6. [API Reference](#api-reference)
7. [n8n Workflow Setup](#n8n-workflow-setup)
8. [Testing the System](#testing-the-system)
9. [Configuration Options](#configuration-options)

---

## Project Overview

The **AI Print Estimator** is an intelligent order intake system for print shops. It accepts unstructured order requests (plain text, emails, or PDF content), uses AI to extract print specifications, calculates pricing, validates feasibility, and integrates with n8n for workflow automation.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Order Intake** | Accept orders in natural language format |
| **AI Extraction** | Use GPT-4 to parse specs from unstructured text |
| **Price Calculation** | Automatic cost estimation with materials, labor, margins |
| **Validation** | Flag missing info, invalid sizes, turnaround issues |
| **Workflow Automation** | n8n integration for approvals and routing |

### Tech Stack

- **Backend**: Python 3.11+ with FastAPI
- **Database**: SQLite (file-based, no setup needed)
- **AI**: OpenAI GPT-4 (with offline fallback)
- **Workflow**: n8n (open-source automation)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
│  (Swagger UI / curl / n8n Webhook / Frontend App)               │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        API LAYER (FastAPI)                       │
│  ┌─────────────────┐    ┌─────────────────┐                     │
│  │  /orders/*      │    │  /webhooks/*    │                     │
│  │  (Auth Required)│    │  (n8n calls)    │                     │
│  └─────────────────┘    └─────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SERVICE LAYER                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ LLM Extractor│  │  Estimator   │  │  Validator   │          │
│  │ (GPT-4/Mock) │  │  (Pricing)   │  │  (Rules)     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                  │
│  ┌──────────────────────────────────────────────────┐           │
│  │  SQLite Database (print_estimator.db)            │           │
│  │  - orders table                                   │           │
│  │  - estimates table                                │           │
│  └──────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### Request Flow

1. **Order Received** → API receives raw text order
2. **AI Extraction** → LLM parses specifications (quantity, size, paper, etc.)
3. **Validation** → Check for missing/invalid data
4. **Estimation** → Calculate pricing breakdown
5. **Storage** → Save order and estimate to database
6. **Response** → Return complete estimate to client
7. **Workflow** → n8n routes for approval/rejection

---

## Component Breakdown

### 1. Main Application (`app/main.py`)

The FastAPI application entry point. Initializes the app, creates database tables, and registers routers.

```python
# Key responsibilities:
- Create FastAPI app with Swagger docs
- Setup CORS middleware
- Register order and webhook routers
- Provide health check endpoint
```

### 2. Configuration (`app/config.py`)

Centralized settings management using Pydantic.

| Setting | Default | Description |
|---------|---------|-------------|
| `api_key` | `dev-api-key...` | API authentication key |
| `openai_api_key` | `""` | OpenAI API key (optional) |
| `database_url` | `sqlite:///./print_estimator.db` | Database connection |
| `digital_threshold` | `500` | Qty threshold for digital vs offset |
| `rush_multiplier` | `1.5` | Rush order price multiplier |
| `rush_days_threshold` | `3` | Days below which rush fee applies |
| `margin_percent` | `0.30` | Profit margin (30%) |

### 3. Database Models (`app/schemas.py`)

Two main tables:

**Orders Table:**
```
id              - Primary key
raw_input       - Original order text
input_type      - text/email/pdf
extracted_specs - JSON of parsed specifications
status          - pending/estimated/approved/rejected
created_at      - Timestamp
```

**Estimates Table:**
```
id          - Primary key
order_id    - Foreign key to orders
breakdown   - JSON pricing breakdown
total_price - Final price
is_valid    - Validation passed?
issues      - List of validation issues
```

### 4. LLM Extractor (`app/services/llm_extractor.py`)

Extracts print specifications from natural language.

**With OpenAI API Key:**
- Sends order text to GPT-4
- Uses structured prompt to extract: quantity, size, paper_type, color, finishing, turnaround

**Without API Key (Mock Mode):**
- Uses regex and keyword matching
- Extracts basic specs for demo purposes

**Extracted Fields:**
| Field | Example | Description |
|-------|---------|-------------|
| quantity | 500 | Number of copies |
| size | A4 | Paper size |
| paper_type | glossy | Paper finish |
| color | full_color | Color mode |
| finishing | ["lamination"] | Post-print options |
| turnaround_days | 3 | Delivery timeline |

### 5. Estimator (`app/services/estimator.py`)

Calculates pricing based on extracted specs.

**Pricing Formula:**
```
Material Cost  = quantity × paper_rate × size_multiplier
Print Cost     = quantity × print_rate × size_multiplier
Setup Cost     = fixed fee (digital: $25, offset: $150)
Finishing Cost = quantity × finishing_rates
─────────────────────────────────────────────────────
Subtotal       = Material + Print + Setup + Finishing
Margin         = Subtotal × 30%
Rush Fee       = (Subtotal + Margin) × 50% [if < 3 days]
─────────────────────────────────────────────────────
TOTAL          = Subtotal + Margin + Rush Fee
```

**Rate Tables:**

| Paper Type | Cost/Sheet |
|------------|------------|
| Bond | $0.02 |
| Recycled | $0.03 |
| Matte | $0.04 |
| Glossy | $0.05 |
| Cardstock | $0.08 |

| Print Method | Color | B&W |
|--------------|-------|-----|
| Digital | $0.15 | $0.03 |
| Offset | $0.08 | $0.02 |

### 6. Validator (`app/services/validator.py`)

Checks order validity before processing.

**Validation Rules:**
- ✓ Quantity: Required, must be 1-100,000
- ✓ Size: Required, must be valid (A3, A4, A5, Letter, Legal, etc.)
- ✓ Paper Type: If provided, must be recognized
- ✓ Turnaround: Minimum 1 day
- ✓ Color: Must be "full_color" or "black_white"

### 7. API Routes (`app/routers/orders.py`)

Protected endpoints requiring `X-API-Key` header.

### 8. Webhook Routes (`app/routers/webhooks.py`)

Open endpoints for n8n integration (no auth required for workflow automation).

---

## Installation & Setup

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Node.js (for n8n) - optional

### Step 1: Navigate to Project

```bash
cd E:\print-estimator
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment (Optional)

Create a `.env` file for custom settings:

```env
API_KEY=your-secure-api-key-here
OPENAI_API_KEY=sk-your-openai-key-here
```

**Note:** The app works without OpenAI key using mock extraction.

---

## Running the Application

### Start the API Server

```bash
uvicorn app.main:app --reload
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Access Points

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | API root |
| http://localhost:8000/docs | Swagger UI (interactive docs) |
| http://localhost:8000/redoc | ReDoc (alternative docs) |
| http://localhost:8000/health | Health check |

---

## API Reference

### Authentication

All `/orders/*` endpoints require the `X-API-Key` header:

```
X-API-Key: dev-api-key-change-in-production
```

### Endpoints

#### 1. Create Order
```http
POST /orders
```

**Request:**
```json
{
  "raw_input": "I need 500 copies of A4 flyers, full color on glossy paper with lamination. Rush delivery in 2 days please.",
  "input_type": "text"
}
```

**Response:**
```json
{
  "id": 1,
  "raw_input": "I need 500 copies of A4 flyers...",
  "input_type": "text",
  "extracted_specs": {
    "quantity": 500,
    "size": "A4",
    "paper_type": "glossy",
    "print_type": null,
    "color": "full_color",
    "finishing": ["lamination"],
    "turnaround_days": 2
  },
  "status": "estimated",
  "created_at": "2024-01-15T10:30:00Z",
  "estimate": {
    "id": 1,
    "order_id": 1,
    "breakdown": {
      "material_cost": 25.0,
      "print_method": "digital",
      "print_cost": 75.0,
      "setup_cost": 25.0,
      "finishing_cost": 50.0,
      "subtotal": 175.0,
      "margin": 52.5,
      "rush_fee": 113.75,
      "total": 341.25
    },
    "total_price": 341.25,
    "is_valid": true,
    "issues": null
  }
}
```

#### 2. Get Order
```http
GET /orders/{order_id}
```

#### 3. Approve/Reject Order
```http
POST /orders/{order_id}/approve
```

**Request:**
```json
{
  "approved": true,
  "notes": "Customer confirmed"
}
```

#### 4. List Orders
```http
GET /orders?skip=0&limit=20
```

#### 5. n8n Create Order (No Auth)
```http
POST /webhooks/n8n/order
```

#### 6. n8n Callback
```http
POST /webhooks/n8n/callback
```

**Request:**
```json
{
  "order_id": 1,
  "action": "approved",
  "reviewer": "john@company.com",
  "notes": "Approved after review"
}
```

---

## n8n Workflow Setup

### Install n8n

```bash
npm install -g n8n
```

### Start n8n

```bash
n8n start
```

Access n8n at: http://localhost:5678

### Import Workflow

1. Open http://localhost:5678
2. Click **Workflows** in sidebar
3. Click **Import from File**
4. Select `E:\print-estimator\n8n\workflow.json`
5. Click **Save**
6. Toggle **Active** to enable

### Workflow Logic

```
┌──────────────┐
│   Webhook    │  ← External system sends order
│ /print-order │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Create Order │  → Calls POST /webhooks/n8n/order
│   (HTTP)     │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Is Valid?   │  ← Checks is_valid from response
└──────┬───────┘
       │
   ┌───┴───┐
   │       │
   ▼       ▼
 Valid   Invalid
   │       │
   ▼       ▼
┌──────┐ ┌────────────┐
│Price │ │  Respond   │
│Check │ │  Invalid   │
└──┬───┘ └────────────┘
   │
   ├─── >= $500 ──→ CSR Review Required
   │
   └─── < $500 ───→ Auto Approve
                         │
                         ▼
                   ┌───────────┐
                   │ Callback  │ → Updates order status
                   │  (HTTP)   │
                   └───────────┘
```

### Test the Workflow

With both API and n8n running:

```bash
curl -X POST http://localhost:5678/webhook/print-order \
  -H "Content-Type: application/json" \
  -d "{\"order_text\": \"100 A4 flyers glossy full color\", \"input_type\": \"text\"}"
```

---

## Testing the System

### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

**Expected:**
```json
{"status": "healthy", "service": "Print Estimator API"}
```

### Test 2: Create Order (Direct API)

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key-change-in-production" \
  -d "{\"raw_input\": \"Need 250 A4 brochures, matte paper, full color, folding\", \"input_type\": \"text\"}"
```

### Test 3: Order with Validation Issues

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key-change-in-production" \
  -d "{\"raw_input\": \"I need some flyers printed\", \"input_type\": \"text\"}"
```

**Expected:** Response with `is_valid: false` and issues listed.

### Test 4: Rush Order

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key-change-in-production" \
  -d "{\"raw_input\": \"URGENT: 100 A4 posters, glossy, full color, need tomorrow\", \"input_type\": \"text\"}"
```

**Expected:** Response includes `rush_fee` in breakdown.

### Test 5: n8n Webhook

```bash
curl -X POST http://localhost:5678/webhook/print-order \
  -H "Content-Type: application/json" \
  -d "{\"order_text\": \"500 business cards, matte, full color\"}"
```

---

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `API_KEY` | Authentication key for /orders endpoints | `dev-api-key-change-in-production` |
| `OPENAI_API_KEY` | OpenAI API key for GPT-4 extraction | `""` (uses mock) |
| `DATABASE_URL` | Database connection string | `sqlite:///./print_estimator.db` |

### Pricing Configuration (in config.py)

| Setting | Default | Description |
|---------|---------|-------------|
| `digital_threshold` | 500 | Orders below this use digital printing |
| `rush_multiplier` | 1.5 | Rush orders cost 50% more |
| `rush_days_threshold` | 3 | Orders under 3 days are "rush" |
| `margin_percent` | 0.30 | 30% profit margin |

---

## Troubleshooting

### "Module not found" Error
```bash
pip install -r requirements.txt
```

### Database Locked
Delete `print_estimator.db` and restart the server.

### n8n Can't Connect to API
Ensure API is running on port 8000 before starting n8n workflow.

### OpenAI Extraction Not Working
Check your `OPENAI_API_KEY` is set correctly. The app will fall back to mock extraction if the key is missing or invalid.

---

## File Structure

```
E:\print-estimator\
│
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Settings management
│   ├── database.py          # SQLAlchemy setup
│   ├── models.py            # Pydantic schemas
│   ├── schemas.py           # Database models
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_extractor.py # AI spec extraction
│   │   ├── estimator.py     # Price calculation
│   │   └── validator.py     # Order validation
│   │
│   └── routers/
│       ├── __init__.py
│       ├── orders.py        # Order API routes
│       └── webhooks.py      # n8n webhook routes
│
├── n8n/
│   └── workflow.json        # n8n workflow definition
│
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── README.md               # Quick start guide
└── DOCUMENTATION.md        # This file
```

---

## Summary

This AI Print Estimator demonstrates:

1. **FastAPI** - Modern Python web framework with auto-generated docs
2. **LLM Integration** - OpenAI GPT-4 for natural language processing
3. **Business Logic** - Pricing engine with configurable rates
4. **Validation** - Input checking and error handling
5. **Database** - SQLAlchemy ORM with SQLite
6. **Workflow Automation** - n8n integration for business processes

The system is designed to be simple yet functional, suitable for demonstrating full-stack AI application development skills.
