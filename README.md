# ConnectVault 🔐

> **Your personal relationship CRM — powered by AI.**  
> Stop losing track of who you met, what you discussed, and who you should follow up with.

ConnectVault is a FastAPI backend for a smart contact management system built for founders and operators. It stores rich context about every person in your network — where you met, what you talked about, what they can help with — and lets you query your entire network in plain English via an AI chat interface powered by Groq (LLaMA 3.3 70B).

---

## Features

- **Full contact CRUD** — store detailed profiles including role, company, social handles, conversation summaries, key points, and follow-ups
- **AI-powered chat** — ask your network questions in natural language ("Who can intro me to VCs in fintech?")
- **Network stats** — instant breakdown of founders, investors, pending follow-ups, and tags
- **Offline fallback** — keyword-based local search kicks in if the AI is unavailable
- **JSON persistence** — lightweight file-based storage, easy to swap for MongoDB or SQLite

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI |
| AI | Groq API (LLaMA 3.3 70B) |
| Storage | JSON file (in-memory + persistent) |
| Validation | Pydantic v2 |

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/tarunmehrda/PRD.git
cd PRD
```

### 2. Install dependencies

```bash
pip install fastapi uvicorn groq pydantic
```

### 3. Add your Groq API key

Open `main.py` and replace the placeholder:

```python
GROQ_API_KEY = "your_groq_api_key_here"
```

> Get a free API key at [console.groq.com](https://console.groq.com)

### 4. Run the server

```bash
uvicorn main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`.  
Interactive docs available at `http://localhost:8000/docs`.

---

## API Reference

### Contacts

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/contacts` | List all contacts |
| `GET` | `/contacts/{id}` | Get a single contact |
| `POST` | `/contacts` | Add a new contact |
| `PUT` | `/contacts/{id}` | Update a contact |
| `DELETE` | `/contacts/{id}` | Delete a contact |
| `GET` | `/stats` | Get network statistics |

### AI Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/ai/chat` | Chat with your network in natural language |

#### Example chat request

```json
POST /ai/chat
{
  "message": "Who in my network can help me with fundraising?",
  "history": []
}
```

#### Example response

```json
{
  "reply": "You have 3 people in your vault who can help with fundraising:\n\n• Priya Sharma (Partner, Sequoia) ..."
}
```

---

## Contact Schema

```json
{
  "name": "Jane Doe",
  "phone": "+1-555-0100",
  "email": "jane@example.com",
  "instagram": "@janedoe",
  "linkedin": "linkedin.com/in/janedoe",
  "company": "Acme Ventures",
  "role": "General Partner",
  "personType": "Investor",
  "metWhere": "YC Demo Day 2024",
  "conversationSummary": "Discussed Series A thesis and warm intro path",
  "keyPoints": "Loves B2B SaaS, ticket size $500K–$2M",
  "followUps": "Send deck by Friday",
  "futureValue": ["Fundraising", "Intros"],
  "tags": ["vc", "b2b", "saas"]
}
```

---

## Production Notes

- **Replace in-memory storage** with MongoDB or SQLite for persistence at scale
- **Tighten CORS** — update `allow_origins` from `["*"]` to your frontend domain
- **Secure the API key** — use environment variables (`.env` + `python-dotenv`) instead of hardcoding
- **Add authentication** — protect endpoints before exposing publicly

---

## License

MIT
