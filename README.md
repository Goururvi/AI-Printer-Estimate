# AI Print Estimator & Order Intake Engine

An AI-powered print order intake and estimation system that accepts unstructured orders, extracts specifications via LLM, calculates pricing, validates feasibility, and orchestrates workflow via n8n.

## Features

- **Order Intake**: Accept plain text, email body, or PDF content
- **AI Extraction**: Extract print specs using OpenAI GPT-4 (with fallback mock extractor)
- **Pricing Engine**: Calculate material, print, setup, finishing costs with margins
- **Validation**: Flag missing specs, invalid sizes, turnaround conflicts
- **n8n Integration**: Workflow orchestration for CSR review, auto-approval, escalation
- **REST API**: Clean FastAPI endpoints with Swagger documentation

## Tech Stack

- Python 3.11+ / FastAPI
- SQLAlchemy + SQLite
- OpenAI GPT-4
- n8n (workflow automation)

## Quick Start

### 1. Install dependencies

```bash
cd print-estimator
pip install -r requirements.txt
```

### 2. Set environment variables (optional)

```bash
# For AI extraction (optional - mock extractor works without it)
set OPENAI_API_KEY=your-api-key

# Custom API key for authentication
set API_KEY=your-secure-api-key
```

### 3. Run the API server

```bash
uvicorn app.main:app --reload
```

API available at: http://localhost:8000
Swagger UI: http://localhost:8000/docs

### 4. Setup n8n

**Install n8n locally:**
```bash
npm install -g n8n
n8n start
```

n8n UI: http://localhost:5678

**Import the workflow:**
1. Open n8n at http://localhost:5678
2. Go to **Workflows** → **Import from File**
3. Select `n8n/workflow.json`
4. Activate the workflow

## n8n Workflow

The workflow handles:
```
Webhook → Create Order → Validate → Route Decision
                              ↓
              ┌───────────────┼───────────────┐
              ↓               ↓               ↓
         Auto-Approve    CSR Review     Reject Invalid
         (< $500)        (>= $500)      (missing specs)
```

**Workflow endpoints:**
- `POST /webhooks/n8n/order` - Create order (called by n8n)
- `POST /webhooks/n8n/callback` - Receive workflow decisions

**Test via n8n webhook:**
```bash
curl -X POST http://localhost:5678/webhook/print-order \
  -H "Content-Type: application/json" \
  -d '{
    "order_text": "I need 200 copies of A4 flyers, full color, glossy paper",
    "input_type": "text"
  }'
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/orders` | Submit order (with API key auth) |
| GET | `/orders/{id}` | Get order with estimate |
| POST | `/orders/{id}/approve` | Approve/reject estimate |
| GET | `/orders` | List all orders |
| POST | `/webhooks/n8n/order` | n8n order creation |
| POST | `/webhooks/n8n/callback` | n8n workflow callback |
| GET | `/health` | Health check |

## Direct API Example

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key-change-in-production" \
  -d '{
    "raw_input": "I need 500 copies of A4 flyers, full color, glossy paper with lamination. Rush delivery in 2 days.",
    "input_type": "text"
  }'
```

## Response Example

```json
{
  "id": 1,
  "status": "estimated",
  "extracted_specs": {
    "quantity": 500,
    "size": "A4",
    "paper_type": "glossy",
    "color": "full_color",
    "finishing": ["lamination"],
    "turnaround_days": 2
  },
  "estimate": {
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
    "is_valid": true
  }
}
```

## Project Structure

```
print-estimator/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Settings
│   ├── models.py            # Pydantic models
│   ├── database.py          # SQLAlchemy setup
│   ├── schemas.py           # DB models
│   ├── services/
│   │   ├── llm_extractor.py # OpenAI spec extraction
│   │   ├── estimator.py     # Pricing calculations
│   │   └── validator.py     # Validation rules
│   └── routers/
│       ├── orders.py        # Order endpoints
│       └── webhooks.py      # n8n webhook endpoints
├── n8n/
│   └── workflow.json        # n8n workflow (import this)
├── requirements.txt
└── README.md
```

## Pricing Logic

| Component | Rate |
|-----------|------|
| Paper (glossy) | $0.05/sheet |
| Paper (matte) | $0.04/sheet |
| Digital print (color) | $0.15/unit |
| Offset print (color) | $0.08/unit |
| Digital setup | $25 |
| Offset setup | $150 |
| Lamination | $0.10/unit |
| Margin | 30% |
| Rush fee (< 3 days) | +50% |

**Print method**: Digital for < 500 qty, Offset for >= 500

## Future Work

- Docker Compose deployment
- Image/artwork validation
- PDF parsing
- Email integration
- MIS system handoff

## License

MIT
