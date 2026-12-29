from sqlalchemy.orm import Session
from .models import ServiceRequest

# Intentionally fictional demo data. Replace these adapters with authenticated airline APIs.
BOOKINGS = {
    "AB123456": {"passenger": "Alex Morgan", "flight": "FL100", "date": "2027-01-15", "route": "Atlanta (ATL) → Denver (DEN)", "status": "Confirmed"},
    "CD789012": {"passenger": "Jordan Lee", "flight": "FL205", "date": "2027-01-18", "route": "Denver (DEN) → Seattle (SEA)", "status": "Confirmed"},
}
FLIGHTS = {
    "FL100": {"route": "Atlanta (ATL) → Denver (DEN)", "status": "On time", "departure": "09:30 local"},
    "FL205": {"route": "Denver (DEN) → Seattle (SEA)", "status": "Delayed 25 minutes", "departure": "14:10 local"},
}
POLICIES = {
    "baggage": "Demo policy: one carry-on and one personal item are included. Checked-bag allowances and fees depend on fare and route; verify against the passenger's actual ticket.",
    "refund": "Demo policy: refund eligibility depends on fare rules, applicable law, and when the ticket was purchased. Basic fares may be non-refundable. Do not promise a refund; create a support request for review.",
    "cancellation": "Demo policy: cancellation options depend on fare rules and timing. A cancellation may result in travel credit rather than a cash refund. This demo does not cancel tickets.",
    "loyalty": "Demo policy: loyalty points and tier benefits depend on the member account and eligible activity. This demo cannot access real loyalty accounts.",
    "pets": "Demo policy: pet acceptance, carrier dimensions, fees, and route restrictions must be confirmed with the airline before travel.",
}


def lookup_booking(reference: str) -> dict:
    return BOOKINGS.get(reference.upper(), {"found": False, "message": "No demo booking found for that reference."})


def flight_status(flight_number: str) -> dict:
    return FLIGHTS.get(flight_number.upper(), {"found": False, "message": "No demo flight found for that number."})


def policy_lookup(topic: str) -> dict:
    key = topic.lower()
    for category, text in POLICIES.items():
        if category in key or key in category:
            return {"topic": category, "policy": text}
    return {"topic": topic, "policy": "I don't have an approved demo policy for that topic. Please contact an airline representative."}


def create_service_request(db: Session, category: str, description: str) -> dict:
    item = ServiceRequest(category=category[:80], description=description[:4000])
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"request_id": item.id, "status": item.status, "message": "Demo support request created. This is not connected to a live airline system."}
