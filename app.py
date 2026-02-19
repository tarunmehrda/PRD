"""
ConnectVault Backend — FastAPI + Groq AI
Run: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import json
import uuid
import os

# ── Groq client ─────────────────────────────────────────────────────────────
from groq import Groq

GROQ_API_KEY = "ENTER_API_KEY"
groq_client = Groq(api_key=GROQ_API_KEY)

# ── App setup ────────────────────────────────────────────────────────────────
app = FastAPI(title="ConnectVault API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── In-memory DB (swap for MongoDB/SQLite in production) ─────────────────────
DB_FILE = "contacts.json"

def load_db():
    """Load contacts from JSON file"""
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {c["id"]: c for c in data.get("contacts", [])}
        except Exception as e:
            print(f"Error loading DB: {e}")
    return {}

def save_db():
    """Save contacts to JSON file"""
    try:
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump({"contacts": list(DB.values())}, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving DB: {e}")

# Load DB from file on startup
DB: dict[str, dict] = load_db()


# ── Models ───────────────────────────────────────────────────────────────────
class Contact(BaseModel):
    name: str
    phone: Optional[str] = ""
    email: Optional[str] = ""
    instagram: Optional[str] = ""
    linkedin: Optional[str] = ""
    company: Optional[str] = ""
    role: Optional[str] = ""
    personType: Optional[str] = ""
    metWhere: Optional[str] = ""
    conversationSummary: Optional[str] = ""
    keyPoints: Optional[str] = ""
    followUps: Optional[str] = ""
    futureValue: Optional[List[str]] = []
    tags: Optional[List[str]] = []
    dateAdded: Optional[str] = ""
    lastInteraction: Optional[str] = ""


class ChatMessage(BaseModel):
    role: str       # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []


# ── Contact Routes ────────────────────────────────────────────────────────────
@app.get("/contacts")
def get_contacts():
    return list(DB.values())


@app.get("/contacts/{contact_id}")
def get_contact(contact_id: str):
    if contact_id not in DB:
        raise HTTPException(404, "Contact not found")
    return DB[contact_id]


@app.post("/contacts", status_code=201)
def create_contact(contact: Contact):
    cid = str(uuid.uuid4())
    today = datetime.now().strftime("%Y-%m-%d")
    record = contact.model_dump()
    record["id"] = cid
    record["dateAdded"] = record["dateAdded"] or today
    record["lastInteraction"] = record["lastInteraction"] or today
    DB[cid] = record
    save_db()
    return record


@app.put("/contacts/{contact_id}")
def update_contact(contact_id: str, contact: Contact):
    if contact_id not in DB:
        raise HTTPException(404, "Contact not found")
    record = contact.model_dump()
    record["id"] = contact_id
    record["lastInteraction"] = datetime.now().strftime("%Y-%m-%d")
    DB[contact_id] = record
    save_db()
    return record


@app.delete("/contacts/{contact_id}")
def delete_contact(contact_id: str):
    if contact_id not in DB:
        raise HTTPException(404, "Contact not found")
    del DB[contact_id]
    save_db()
    return {"deleted": contact_id}


@app.get("/stats")
def get_stats():
    contacts = list(DB.values())
    return {
        "total": len(contacts),
        "investors": sum(1 for c in contacts if c.get("personType") == "Investor"),
        "founders": sum(1 for c in contacts if c.get("personType") == "Founder"),
        "followUps": sum(1 for c in contacts if c.get("followUps")),
        "tags": list({t for c in contacts for t in c.get("tags", [])}),
    }


# ── AI Chat Route ─────────────────────────────────────────────────────────────
@app.post("/ai/chat")
def ai_chat(req: ChatRequest):
    contacts = list(DB.values())

    context_lines = []
    for c in contacts:
        context_lines.append(f"""
• {c['name']} ({c.get('role','')}, {c.get('company','')}) — {c.get('personType','')}
  Met: {c.get('metWhere','')} on {c.get('dateAdded','')}
  Discussion: {c.get('conversationSummary','')}
  Key Points: {c.get('keyPoints','')}
  Follow-up: {c.get('followUps','')}
  Can help with: {', '.join(c.get('futureValue', []))}
  Tags: {', '.join(c.get('tags', []))}
  Contact: {c.get('phone','')} | {c.get('email','')} | {c.get('instagram','')}
""")

    system_prompt = f"""You are ConnectVault AI — a sharp, intelligent relationship assistant for a founder/operator.
You have full access to their personal contact vault. Answer questions about their network clearly and helpfully.

CONTACT DATABASE ({len(contacts)} people):
{''.join(context_lines)}

Response rules:
- Be direct, warm, and actionable
- Always include: name, why relevant, what was discussed, contact info
- Use clean formatting with line breaks
- If multiple matches, list all
- For follow-ups, highlight urgency
- Keep responses under 300 words unless asked for more"""

    messages = [{"role": m.role, "content": m.content} for m in req.history[-8:]]
    messages.append({"role": "user", "content": req.message})

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": system_prompt}] + messages,
            max_tokens=800,
            temperature=0.65,
        )
        reply = response.choices[0].message.content
        return {"reply": reply}
    except Exception as e:
        print(f"Groq API Error: {e}")
        
        # Smarter Fallback: Natural Language Keywords
        query = req.message.lower()
        query_words = set(query.split())
        matches = []
        
        for c in contacts:
            name = c.get('name', '').lower()
            company = (c.get('company', '') or '').lower()
            role = (c.get('role', '') or '').lower()
            tags = [t.lower() for t in c.get('tags', [])]
            
            # Check if name/company is mentioned in query, or if query keywords match fields
            if (name in query or 
                company in query and len(company) > 3 or
                any(word in name for word in query_words if len(word) > 2) or
                any(word in tags for word in query_words)):
                matches.append(c)
        
        if matches:
            reply = "⚠️ (AI Offline - Local Fallback)\n\nI found the following matches in your vault:\n"
            for m in matches:
                reply += f"\n• **{m['name']}**"
                if m.get('role') or m.get('company'):
                    reply += f" ({m.get('role','')}, {m.get('company','')})"
                if m.get('phone'):
                    reply += f"\n  📞 Phone: {m['phone']}"
                if m.get('email'):
                    reply += f"\n  📧 Email: {m['email']}"
                if m.get('followUps'):
                    reply += f"\n  ⚡ Follow-up: {m['followUps']}"
                reply += "\n"
            return {"reply": reply}
            
        raise HTTPException(500, f"AI Error & No local matches: {str(e)}")


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ConnectVault API running", "contacts": len(DB)}