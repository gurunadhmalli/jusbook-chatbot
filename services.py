"""
Core logic for slots, services, booking, contact, and persistence.
Uses local JSON files: data.json and bookings.json
"""

import json
from pathlib import Path
from datetime import datetime

DATA_FILE = Path("data.json")
BOOKINGS_FILE = Path("bookings.json")

# ensure bookings file exists
if not BOOKINGS_FILE.exists():
    BOOKINGS_FILE.write_text("[]")


def _read_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError("data.json not found. Please create it.")
    return json.loads(DATA_FILE.read_text())


def _read_bookings():
    return json.loads(BOOKINGS_FILE.read_text())


def _write_bookings(bookings):
    BOOKINGS_FILE.write_text(json.dumps(bookings, indent=2, default=str))


def get_slots():
    d = _read_data()
    return d.get("slots", [])


def get_services():
    d = _read_data()
    return d.get("services", [])


def get_contact():
    d = _read_data()
    return d.get("contact", {})


def find_slot(slot_id: int):
    slots = get_slots()
    for s in slots:
        if s.get("id") == slot_id:
            return s
    return None


def book_slot(slot_id: int, user_name: str, contact: str = None, note: str = None, service: str = None):
    """
    Book a slot and optionally specify a service.
    """
    slot = find_slot(slot_id)
    if slot is None:
        raise ValueError(f"Slot id {slot_id} not found.")
    if not slot.get("available", True):
        raise ValueError(f"Slot id {slot_id} is already booked.")

    # mark booked in data.json (update available -> false)
    data = _read_data()
    for s in data.get("slots", []):
        if s.get("id") == slot_id:
            s["available"] = False
            s["booked_by"] = user_name
            s["booked_at"] = datetime.utcnow().isoformat()
            s["service"] = service  # store service booked
            break
    DATA_FILE.write_text(json.dumps(data, indent=2, default=str))

    # add to bookings.json
    bookings = _read_bookings()
    booking = {
        "slot_id": slot_id,
        "slot_time": slot.get("time"),
        "user_name": user_name,
        "contact": contact,
        "service": service,
        "note": note,
        "created_at": datetime.utcnow().isoformat(),
    }
    bookings.append(booking)
    _write_bookings(bookings)
    return booking


def get_bookings():
    return _read_bookings()


def broadcast_slots(slots=None):
    """
    Return a short human readable summary of available slots.
    """
    if slots is None:
        slots = get_slots()
    available = [s for s in slots if s.get("available", True)]
    if not available:
        return "No slots available right now."
    lines = ["Available slots:"]
    for s in available:
        lines.append(f"#{s['id']} — {s['time']}")
    return "\n".join(lines)


# ✅ NEW WRAPPER for app.py compatibility
def create_booking(slot_id: int, user_name: str, contact: str = None, note: str = None, service: str = None):
    """
    Wrapper for book_slot to keep app.py imports working.
    """
    return book_slot(slot_id, user_name, contact, note, service)
