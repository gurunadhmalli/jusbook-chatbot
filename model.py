"""
Very small rule-based "model" to detect intent and simple entities.
Expanded keywords for better understanding of services-related queries
and added service extraction for bookings.
"""

import re
from typing import Tuple, Dict
from services import get_services  # ✅ consistent with app.py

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
    """
    Returns (intent, entities)
    Entities may include: slot_id (int), name (str), service (str)
    """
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

    # fallback
    return "unknown", {}

