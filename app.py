"""
FastAPI app for rule-based intent detection and entity extraction.
Supports booking specific services along with slots and names.
"""

import re
from typing import Tuple, Dict
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from services import get_services, get_slots, get_contact, broadcast_slots, create_booking

# Create FastAPI app ✅
app = FastAPI(title="Intent Detection API", version="1.0.0")

# Allow CORS so Streamlit can access it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# simple keywords -> intent mapping
INTENT_KEYWORDS = {
    "greet": ["hi", "hello", "hey", "good morning", "good evening", "good afternoon"],
    "slots": ["slots", "available", "availability", "open slots"],
    "services": [
        "services", "what do you offer", "offerings", "list services",
        "consultation", "business services", "service business", "service"
    ],
    "contact": ["contact", "phone", "email", "reach", "call"],
    "book": ["book", "reserve", "appointment", "schedule"],
    "upcoming": ["upcoming", "bookings", "my bookings", "events"],
}


def parse_intent(text: str) -> Tuple[str, Dict]:
    t = text.lower()
    entities = {}

    # detect greeting
    for kw in INTENT_KEYWORDS["greet"]:
        if kw in t:
            return "greet", {}

    # detect book first (higher priority)
    for kw in INTENT_KEYWORDS["book"]:
        if kw in t:
            # slot id extraction
            m = re.search(r"slot\s*[:#]?\s*(\d+)", t)
            if not m:
                m = re.search(r"#\s*(\d+)", t)
            if m:
                entities["slot_id"] = int(m.group(1))

            # name extraction
            m2 = re.search(r"for\s+([a-zA-Z ]{2,30})", text, re.IGNORECASE)
            if m2:
                entities["name"] = m2.group(1).strip()

            # service extraction (dynamic)
            services_list = get_services()
            for s in services_list:
                service_name = s.get("name", "").lower()
                if service_name and service_name in t:
                    entities["service"] = s["name"]
                    break

            return "book", entities

    # slots / availability
    for kw in INTENT_KEYWORDS["slots"]:
        if kw in t:
            return "slots", {}

    # services listing
    for kw in INTENT_KEYWORDS["services"]:
        if kw in t:
            return "services", {}
    if re.search(r"\b(service|consultation|business)\b", t):
        return "services", {}

    # contact
    for kw in INTENT_KEYWORDS["contact"]:
        if kw in t:
            return "contact", {}

    # upcoming bookings
    for kw in INTENT_KEYWORDS["upcoming"]:
        if kw in t:
            return "upcoming", {}

    return "unknown", {}


# ✅ FastAPI routes
@app.get("/")
def root():
    return {"message": "Welcome to the Intent Detection API!"}

@app.get("/parse-intent/")
def get_intent(q: str):
    intent, entities = parse_intent(q)
    return {"intent": intent, "entities": entities}


@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_message = data.get("message", "")
    user_name = data.get("user_name", "Guest")

    intent, entities = parse_intent(user_message)

    # Respond based on intent
    if intent == "greet":
        reply = f"Hello {user_name}! How can I help you today?"

    elif intent == "slots":
        reply = broadcast_slots()

    elif intent == "services":
        services = get_services()
        if services:
            reply = "We offer:\n" + "\n".join(f"- {s['name']}" for s in services)
        else:
            reply = "No services available right now."

    elif intent == "contact":
        contact = get_contact()
        reply = f"📞 Contact: {contact.get('phone', 'N/A')}, 📧 Email: {contact.get('email', 'N/A')}"

    elif intent == "book":
        slot_id = entities.get("slot_id")
        service = entities.get("service")
        if not slot_id:
            reply = "Please specify a slot ID to book (e.g., 'book slot #1')."
        else:
            try:
                booking = create_booking(slot_id, user_name, service=service)
                reply = f"✅ Booking confirmed for slot #{slot_id}"
                if service:
                    reply += f" ({service})"
            except Exception as e:
                reply = f"⚠️ Booking failed: {e}"

    elif intent == "upcoming":
        reply = "Fetching upcoming bookings is not implemented yet."

    else:
        reply = "Sorry, I didn't understand that. Can you rephrase?"

    return {"reply": reply}
