# Technologies Explained - Simple Guide

This document explains every technology used in the Print Estimator project in the simplest way possible.

---

## Table of Contents
1. [Python](#1-python)
2. [FastAPI](#2-fastapi)
3. [Uvicorn](#3-uvicorn)
4. [Pydantic](#4-pydantic)
5. [SQLAlchemy](#5-sqlalchemy)
6. [SQLite](#6-sqlite)
7. [OpenRouter API (LLM)](#7-openrouter-api-llm)
8. [n8n](#8-n8n)
9. [REST API](#9-rest-api)
10. [JSON](#10-json)
11. [HTTP Methods](#11-http-methods)
12. [Webhooks](#12-webhooks)
13. [Environment Variables](#13-environment-variables)
14. [Email (SMTP)](#14-email-smtp)
15. [localStorage](#15-localstorage)

---

## 1. Python

### What is it?
Python is a programming language. It's known for being easy to read and write.

### Why use it?
- Simple syntax (reads like English)
- Huge library ecosystem
- Great for AI/ML applications
- Fast development speed

### In this project:
All backend code is written in Python.

### Example:
```python
# This is Python - simple and readable
def add_numbers(a, b):
    return a + b

result = add_numbers(5, 3)
print(result)  # Output: 8
```

---

## 2. FastAPI

### What is it?
FastAPI is a Python framework for building web APIs. Think of it as a toolkit that makes creating web services easy.

### Why use it?
- **Fast** to code (less boilerplate)
- **Fast** performance (one of the fastest Python frameworks)
- **Auto documentation** (creates Swagger UI automatically)
- **Type checking** (catches errors before running)

### In this project:
FastAPI handles all HTTP requests (when someone calls our API).

### Example:
```python
from fastapi import FastAPI

app = FastAPI()

# This creates an endpoint at /hello
@app.get("/hello")
def say_hello():
    return {"message": "Hello World"}

# Now visiting http://localhost:8000/hello returns {"message": "Hello World"}
```

### Visual:
```
User Request                     FastAPI                      Response
     │                              │                            │
     │  GET /hello ───────────────► │                            │
     │                              │  runs say_hello()          │
     │                              │  ─────────────────────►    │
     │  ◄─────────────────────────  │  {"message": "Hello"}      │
```

---

## 3. Uvicorn

### What is it?
Uvicorn is a web server. It's the engine that runs your FastAPI application.

### Simple analogy:
- FastAPI = The car's design and features
- Uvicorn = The engine that makes the car run

### Why use it?
- Very fast (handles many requests)
- Works perfectly with FastAPI
- Easy to use

### In this project:
We start the app with: `uvicorn app.main:app --reload`

### What the command means:
```
uvicorn app.main:app --reload
   │      │    │       │
   │      │    │       └── Auto-restart when code changes
   │      │    └── The FastAPI app variable
   │      └── main.py file in app folder
   └── The uvicorn server
```

---

## 4. Pydantic

### What is it?
Pydantic is a data validation library. It checks if data is in the correct format.

### Simple analogy:
Like a bouncer at a club checking IDs - only lets valid data through.

### Why use it?
- Catches bad data automatically
- Converts data types (string "5" → integer 5)
- Creates clear error messages

### In this project:
Validates incoming order requests and API responses.

### Example:
```python
from pydantic import BaseModel

# Define what valid data looks like
class Order(BaseModel):
    quantity: int      # Must be a number
    size: str          # Must be text

# Valid - works fine
order = Order(quantity=500, size="A4")

# Invalid - Pydantic raises error
order = Order(quantity="not a number", size="A4")
# Error: quantity must be an integer
```

### Visual:
```
Incoming Data                  Pydantic                    Result
     │                            │                           │
     │  {quantity: "500"}  ──────►│                           │
     │                            │  Validates & converts     │
     │                            │  ──────────────────►      │
     │  ◄─────────────────────────│  {quantity: 500} ✓        │
     │                            │                           │
     │  {quantity: "abc"}  ──────►│                           │
     │                            │  Invalid!                 │
     │  ◄─────────────────────────│  Error message ✗         │
```

---

## 5. SQLAlchemy

### What is it?
SQLAlchemy is an ORM (Object-Relational Mapper). It lets you work with databases using Python code instead of SQL queries.

### Simple analogy:
Like a translator between Python and the database.

### Why use it?
- Write Python, not SQL
- Works with many databases (SQLite, PostgreSQL, MySQL)
- Prevents SQL injection attacks
- Easier to maintain

### In this project:
Manages the orders and estimates tables.

### Example:
```python
# WITHOUT SQLAlchemy (raw SQL)
cursor.execute("INSERT INTO orders (quantity, size) VALUES (500, 'A4')")

# WITH SQLAlchemy (Python objects)
order = Order(quantity=500, size="A4")
db.add(order)
db.commit()

# Both do the same thing, but SQLAlchemy is cleaner
```

### Visual:
```
Python Code                 SQLAlchemy                  Database
     │                          │                          │
     │  order = Order(...)      │                          │
     │  db.add(order)    ──────►│                          │
     │                          │  INSERT INTO orders...   │
     │                          │  ──────────────────────► │
     │                          │                          │  Saved!
```

---

## 6. SQLite

### What is it?
SQLite is a database that stores data in a single file. No server setup needed.

### Simple analogy:
Like an Excel file, but for applications. Just a file on your computer.

### Why use it?
- Zero configuration (just works)
- No separate server to run
- Perfect for small/medium projects
- Great for development and demos

### In this project:
Stores all orders and estimates in `print_estimator.db` file.

### Comparison:
```
SQLite:
- Single file (print_estimator.db)
- No installation
- Good for: demos, small apps, development

PostgreSQL/MySQL:
- Separate server process
- Needs installation and configuration
- Good for: production, large scale, multiple users
```

---

## 7. OpenRouter API (LLM)

### What is it?
OpenRouter is a unified API that provides access to multiple LLMs (GPT-4, Claude, Llama, etc.) through a single endpoint.

### Simple analogy:
Like a universal remote that works with any TV brand - one API for many AI models.

### Why use it?
- Access multiple AI models (OpenAI, Anthropic, Google, Meta)
- Single API key for all models
- Easy to switch between models
- Often cheaper than direct API access

### In this project:
Reads order requests like "I need 500 A4 flyers" and extracts:
- quantity: 500
- size: A4
- type: flyers

### Example:
```python
# Input (messy human text)
"Hey, I need about 500 copies of some A4 flyers,
 make them glossy and full color please, need it in 2 days!"

# Output (structured data from LLM)
{
    "quantity": 500,
    "size": "A4",
    "paper_type": "glossy",
    "color": "full_color",
    "turnaround_days": 2
}
```

### Available Models:
```
openai/gpt-4           - OpenAI GPT-4
openai/gpt-3.5-turbo   - Cheaper, faster
anthropic/claude-3-sonnet - Anthropic Claude
google/gemini-pro      - Google Gemini
meta-llama/llama-3-70b - Meta Llama (open source)
```

### Visual:
```
Unstructured Text            OpenRouter                 Structured Data
       │                         │                            │
       │  "500 A4 glossy..."     │                            │
       │  ─────────────────────► │                            │
       │                         │  Routes to chosen LLM      │
       │                         │  ─────────────────────►    │
       │                         │  {quantity: 500, ...}      │
```

### Mock Mode:
The project works WITHOUT an API key using keyword-based extraction (MOCK_MODE=true).
This is great for testing without spending API credits.

---

## 8. n8n

### What is it?
n8n (pronounced "n-eight-n") is a workflow automation tool. It connects different services and automates tasks.

### Simple analogy:
Like IFTTT or Zapier, but self-hosted and more powerful. "If this happens, then do that."

### Why use it?
- Visual workflow builder (drag and drop)
- Connects to hundreds of services
- Free and open source
- Self-hosted (you control your data)

### In this project:
Handles the business workflow:
1. Receive order
2. Check if valid
3. Auto-approve small orders OR send large orders for review

### Visual:
```
┌─────────────────────────────────────────────────────────────┐
│                     n8n Workflow                             │
│                                                              │
│   ┌──────┐    ┌──────────┐    ┌─────────┐    ┌──────────┐  │
│   │Webhook│───►│Create    │───►│ Valid?  │───►│ Price    │  │
│   │      │    │Order     │    │         │    │ Check    │  │
│   └──────┘    └──────────┘    └────┬────┘    └────┬─────┘  │
│                                    │              │         │
│                                    ▼              ▼         │
│                               ┌────────┐    ┌──────────┐   │
│                               │Reject  │    │Auto/     │   │
│                               │Invalid │    │Manual    │   │
│                               └────────┘    └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 9. REST API

### What is it?
REST API is a way for applications to talk to each other over the internet using standard HTTP.

### Simple analogy:
Like a restaurant menu:
- You (client) look at the menu (API documentation)
- You order (make a request)
- Kitchen (server) prepares food (processes request)
- Waiter brings food (returns response)

### Key concepts:
```
ENDPOINT = The URL you call
           Example: /orders

METHOD   = What action you want
           GET    = Read data
           POST   = Create data
           PUT    = Update data
           DELETE = Remove data

REQUEST  = What you send
RESPONSE = What you get back
```

### In this project:
```
GET  /orders      → Get list of all orders
GET  /orders/1    → Get order with ID 1
POST /orders      → Create a new order
POST /orders/1/approve → Approve order 1
```

---

## 10. JSON

### What is it?
JSON (JavaScript Object Notation) is a text format for storing and exchanging data.

### Simple analogy:
Like a universal language that all programming languages understand.

### Why use it?
- Human readable
- Easy to parse
- Standard format for web APIs
- Lightweight

### Example:
```json
{
    "name": "John",
    "age": 30,
    "items": ["apple", "banana"],
    "address": {
        "city": "New York",
        "zip": "10001"
    }
}
```

### In this project:
All API requests and responses use JSON format.

---

## 11. HTTP Methods

### What are they?
HTTP methods tell the server what action you want to perform.

### The main methods:

| Method | Purpose | Example |
|--------|---------|---------|
| GET | Read/retrieve data | Get order details |
| POST | Create new data | Create new order |
| PUT | Update existing data | Update entire order |
| PATCH | Partial update | Update just the status |
| DELETE | Remove data | Delete an order |

### Visual:
```
┌─────────────────────────────────────────────────────────┐
│                    HTTP Methods                          │
├─────────┬───────────────────────────────────────────────┤
│   GET   │  📖 "Show me the data"                        │
├─────────┼───────────────────────────────────────────────┤
│  POST   │  ➕ "Create something new"                    │
├─────────┼───────────────────────────────────────────────┤
│   PUT   │  🔄 "Replace this completely"                 │
├─────────┼───────────────────────────────────────────────┤
│  PATCH  │  ✏️ "Update just this part"                   │
├─────────┼───────────────────────────────────────────────┤
│ DELETE  │  🗑️ "Remove this"                             │
└─────────┴───────────────────────────────────────────────┘
```

---

## 12. Webhooks

### What is it?
A webhook is a way for one application to send real-time data to another when something happens.

### Simple analogy:
- **Regular API**: You keep calling to ask "Any news? Any news? Any news?"
- **Webhook**: "Don't call me, I'll call you when something happens"

### Why use them?
- Real-time updates
- More efficient (no constant checking)
- Automated workflows

### In this project:
n8n exposes a webhook URL. When you POST to it, the workflow starts automatically.

### Visual:
```
Without Webhook (Polling):
┌────────┐                    ┌────────┐
│ Client │ ──── Any updates? ─► Server │
│        │ ◄─── No ──────────│        │
│        │ ──── Any updates? ─►        │
│        │ ◄─── No ──────────│        │
│        │ ──── Any updates? ─►        │
│        │ ◄─── Yes! ────────│        │
└────────┘                    └────────┘

With Webhook:
┌────────┐                    ┌────────┐
│ Client │   (waiting...)     │ Server │
│        │                    │        │
│        │ ◄─── Event! ───────│        │
└────────┘                    └────────┘
```

---

## 13. Environment Variables

### What are they?
Environment variables are settings stored outside your code, usually for sensitive data.

### Simple analogy:
Like a secret note that only your computer knows. Not written in the code where others might see it.

### Why use them?
- **Security**: Keep API keys out of code
- **Flexibility**: Different settings for dev/production
- **Safety**: Don't accidentally commit secrets to Git

### In this project:
```bash
# .env file (not committed to Git)
API_KEY=my-secret-key
OPENAI_API_KEY=sk-abc123...
```

### How it works:
```
Code:
settings.api_key  →  Reads from environment

Environment:
API_KEY=secret123

Result:
settings.api_key = "secret123"
```

---

## How Everything Connects

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FULL SYSTEM FLOW                              │
└─────────────────────────────────────────────────────────────────────┘

1. USER opens FRONTEND (HTML/CSS/JS)
   │
   ▼
2. FRONTEND loads API key from localStorage
   │
   ▼
3. USER submits order via form
   │
   ▼
4. UVICORN (web server) receives request
   │
   ▼
5. FASTAPI routes to correct endpoint
   │
   ▼
6. PYDANTIC validates the input data
   │
   ▼
7. OPENROUTER API extracts specs from text (or MOCK MODE)
   │
   ▼
8. PYTHON code calculates pricing
   │
   ▼
9. SQLALCHEMY saves to SQLite database
   │
   ▼
10. EMAIL SERVICE sends confirmation (if configured)
    │
    ▼
11. PYDANTIC formats the response
    │
    ▼
12. JSON sent back to FRONTEND
    │
    ▼
13. DASHBOARD updates with new stats
    │
    ▼
14. N8N workflow handles approval routing (optional)


┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ Frontend │    │  FastAPI │    │OpenRouter│    │ Database │    │  Email   │
│ (Browser)│    │ +Uvicorn │    │   LLM    │    │  SQLite  │    │  SMTP    │
└────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘
     │               │               │               │               │
     │  HTTP POST    │               │               │               │
     │──────────────►│               │               │               │
     │               │               │               │               │
     │               │  Extract specs│               │               │
     │               │──────────────►│               │               │
     │               │               │               │               │
     │               │◄──────────────│               │               │
     │               │  JSON specs   │               │               │
     │               │               │               │               │
     │               │  Save order   │               │               │
     │               │──────────────────────────────►│               │
     │               │               │               │               │
     │               │  Send email   │               │               │
     │               │──────────────────────────────────────────────►│
     │               │               │               │               │
     │◄──────────────│               │               │               │
     │  JSON Response│               │               │               │
     │               │               │               │               │
     │  Update UI    │               │               │               │
     │  + Dashboard  │               │               │               │
```

---

## 14. Email (SMTP)

### What is it?
SMTP (Simple Mail Transfer Protocol) is the standard way to send emails programmatically.

### Simple analogy:
Like the postal service for emails - it delivers your message from your server to the recipient's inbox.

### Why use it?
- Send automated notifications
- Keep customers informed
- Professional communication
- No manual email sending needed

### In this project:
Sends emails when:
- Order is created (confirmation)
- Order is approved
- Order is rejected

### Configuration:
```bash
# .env file
EMAIL_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Visual:
```
Order Created              Email Service              Customer
     │                          │                        │
     │  Send confirmation       │                        │
     │  ───────────────────────►│                        │
     │                          │  SMTP to Gmail/etc     │
     │                          │  ─────────────────────►│
     │                          │                        │  📧 Email received!
```

---

## 15. localStorage

### What is it?
localStorage is browser storage that persists data even after closing the browser.

### Simple analogy:
Like a notepad in your browser that remembers things between visits.

### Why use it?
- Remember user preferences
- Store API keys locally (not on server)
- No login required
- Data stays on user's device

### In this project:
Stores the API key so users don't have to enter it every time.

### Example:
```javascript
// Save API key
localStorage.setItem('api_key', 'my-secret-key');

// Retrieve API key
const key = localStorage.getItem('api_key');

// Remove API key
localStorage.removeItem('api_key');
```

### Visual:
```
User enters API key          Browser localStorage         Next visit
       │                            │                         │
       │  Save key                  │                         │
       │  ─────────────────────────►│                         │
       │                            │  Stored locally         │
       │                            │                         │
       │                            │  ◄────────────────────  │
       │                            │  Auto-fill key          │
```

---

## Quick Reference Card

| Tech | One-Line Description |
|------|---------------------|
| **Python** | The programming language everything is written in |
| **FastAPI** | Web framework that creates API endpoints |
| **Uvicorn** | Server that runs the FastAPI app |
| **Pydantic** | Validates data and ensures correct types |
| **SQLAlchemy** | Talks to database using Python code |
| **SQLite** | Simple file-based database |
| **OpenRouter** | Unified API for multiple LLMs (GPT-4, Claude, etc.) |
| **n8n** | Automates workflows visually |
| **REST API** | Standard way for apps to communicate |
| **JSON** | Data format for requests/responses |
| **HTTP Methods** | GET/POST/PUT/DELETE actions |
| **Webhooks** | Auto-notifications when events happen |
| **Env Variables** | Secure way to store secrets |
| **SMTP** | Protocol for sending emails |
| **localStorage** | Browser storage for user preferences |

---

## Learning Resources

| Tech | Free Learning Resource |
|------|----------------------|
| Python | python.org/doc/tutorial |
| FastAPI | fastapi.tiangolo.com/tutorial |
| SQLAlchemy | docs.sqlalchemy.org/tutorial |
| Pydantic | docs.pydantic.dev |
| OpenRouter | openrouter.ai/docs |
| n8n | docs.n8n.io |
| REST APIs | restfulapi.net |
| JSON | json.org |

---

This covers all technologies used in the Print Estimator project. Each one serves a specific purpose and together they create a complete, functional system.
