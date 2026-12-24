import asyncio
import csv
import os
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import streamlit as st
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.fallback import FallbackModel

FOLDER = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("MODEL", "google:gemini-3.5-flash-lite")
PK = ZoneInfo("Asia/Karachi")

MENU = {
    "S1": ("Chicken corn soup", 450), "S2": ("Vegetable spring rolls", 550),
    "S3": ("Dahi baray", 400), "S4": ("Fish fingers", 950),
    "M1": ("Chicken karahi half", 1400), "M2": ("Mutton karahi half", 2600),
    "M3": ("Chicken biryani", 550), "M4": ("Daal makhani", 700),
    "M5": ("Grilled chicken", 1250), "M6": ("Beef burger", 900),
    "M7": ("Vegetable Alfredo pasta", 1100), "B1": ("Chicken tikka", 500),
    "B2": ("Seekh kebab", 900), "B3": ("Malai boti", 950),
    "R1": ("Tandoori roti", 40), "R2": ("Garlic naan", 180),
    "D1": ("Gulab jamun", 350), "D2": ("Kheer", 300),
    "D3": ("Chocolate brownie", 500), "K1": ("Mint margarita", 350),
    "K2": ("Lassi", 300), "K3": ("Soft drink", 150), "K4": ("Mineral water", 80),
}
FEES = {"clifton": 100, "dha": 150, "saddar": 200, "pechs": 250}
TABLES = {1: 2, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 4, 8: 6, 9: 6, 10: 10}
EMAIL = r"[^@\s]+@[^@\s]+\.[^@\s]+"
YES = {"yes", "confirm", "haan", "ji haan"}


@dataclass
class Session:
    message: str = ""
    turn: int = 0
    pending: dict | None = None
    booking: dict | None = None
    last_id: str = ""


def now_pk() -> datetime:
    return datetime.now(PK)


def said_yes(s: Session, draft: dict | None) -> bool:
    return bool(draft) and draft["turn"] < s.turn and s.message.strip(" .!").lower() in YES


def read_rows(name: str) -> list[dict]:
    with open(os.path.join(FOLDER, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def add_row(name: str, row: list) -> None:
    with open(os.path.join(FOLDER, name), "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(row)


def prepare_order(ctx: RunContext[Session], name: str, email: str, address: str,
                  area: str, items: dict[str, int]) -> str:
    """Check an order and calculate the total. items maps menu code to quantity, e.g. {"M3": 2}."""
    ctx.deps.pending = None
    now = now_pk()
    opens = time(14, 0) if now.weekday() == 4 else time(12, 0)
    if not opens <= now.time() <= time(22, 15):
        return f"Delivery orders are accepted only from {opens:%H:%M} to 22:15."
    if not name.strip() or not address.strip():
        return "Name and address are required."
    if not re.fullmatch(EMAIL, email):
        return "Invalid email."
    if area.lower() not in FEES:
        return "We deliver only to Clifton, DHA, Saddar and PECHS."
    if not items or any(c not in MENU or not 1 <= q <= 20 for c, q in items.items()):
        return "Use valid menu codes and quantities from 1 to 20. Larger orders go to the manager."
    subtotal = sum(MENU[c][1] * q for c, q in items.items())
    if subtotal < 800:
        return f"Minimum order is Rs 800. Current subtotal is Rs {subtotal}."
    fee = FEES[area.lower()]
    summary = ", ".join(f"{q} x {MENU[c][0]}" for c, q in items.items())
    ctx.deps.pending = {
        "name": name, "email": email, "address": f"{address}, {area}", "items": summary,
        "quantity": sum(items.values()), "total": subtotal + fee, "turn": ctx.deps.turn,
    }
    return (f"{summary}. Address: {address}, {area}. Subtotal Rs {subtotal}, delivery Rs {fee}, "
            f"total Rs {subtotal + fee}. Ask the customer to reply yes.")


def save_order(ctx: RunContext[Session]) -> str:
    """Save the prepared order after the customer replies yes."""
    p = ctx.deps.pending
    if not said_yes(ctx.deps, p):
        return "Not saved. Show the order summary and wait for the customer to reply yes."
    order_id = "ORD-" + uuid.uuid4().hex[:8].upper()
    add_row("orders.csv", [order_id, p["name"], p["email"], p["address"], p["items"],
                           p["quantity"], p["total"], "confirmed",
                           now_pk().isoformat(timespec="seconds")])
    ctx.deps.pending = None
    ctx.deps.last_id = order_id
    return f"Order saved. Order ID: {order_id}"


def free_table(start: datetime, party: int) -> int | None:
    busy = {int(r["table_no"]) for r in read_rows("reservations.csv")
            if r["status"] == "confirmed" and abs(start - datetime.fromisoformat(
                f"{r['date']} {r['start_time']}")) < timedelta(minutes=90)}
    for number, seats in sorted(TABLES.items(), key=lambda t: t[1]):
        if seats >= party and number not in busy:
            return number
    return None


def check_booking(ctx: RunContext[Session], name: str, email: str,
                  date: str, start_time: str, party_size: int) -> str:
    """Check availability. date is YYYY-MM-DD, start_time is 24-hour HH:MM."""
    ctx.deps.booking = None
    try:
        start = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
    except ValueError:
        return "Invalid date or time."
    now = now_pk().replace(tzinfo=None)
    first = start.replace(hour=14 if start.weekday() == 4 else 12, minute=0)
    last = start.replace(hour=21, minute=30)
    if not name.strip() or not re.fullmatch(EMAIL, email):
        return "A name and a valid email are required."
    if start <= now or (start.date() - now.date()).days > 30:
        return "Choose a future time within the next 30 days."
    if not first <= start <= last:
        return f"Start time must be from {first:%H:%M} to 21:30 that day."
    if not 1 <= party_size <= 10:
        return "Party size must be 1 to 10. Larger groups must contact the manager."
    table = free_table(start, party_size)
    if not table:
        slot, options = first, []
        while slot <= last:
            if slot > now and free_table(slot, party_size):
                options.append(slot)
            slot += timedelta(minutes=30)
        options.sort(key=lambda s: abs(s - start))
        return "No table at that time. Free times: " + (
            ", ".join(f"{s:%H:%M}" for s in options[:3]) or "none that day")
    ctx.deps.booking = {"name": name, "email": email, "date": date,
                        "start": f"{start:%H:%M}", "party": party_size, "turn": ctx.deps.turn}
    return (f"Table {table} is free for {party_size} on {date} at {start:%H:%M}. "
            "Ask the customer to reply yes.")


def save_booking(ctx: RunContext[Session]) -> str:
    """Save the checked reservation after the customer replies yes."""
    b = ctx.deps.booking
    if not said_yes(ctx.deps, b):
        return "Not saved. Check availability and wait for the customer to reply yes."
    table = free_table(datetime.fromisoformat(f"{b['date']} {b['start']}"), b["party"])
    if not table:
        return "That slot was just taken. Check another time."
    booking_id = "RES-" + uuid.uuid4().hex[:8].upper()
    add_row("reservations.csv", [booking_id, b["name"], b["email"], b["date"],
                                 b["start"], b["party"], table, "confirmed"])
    ctx.deps.booking = None
    ctx.deps.last_id = booking_id
    return f"Reserved table {table}. Reservation ID: {booking_id}"


def record_complaint(ctx: RunContext[Session], order_id: str, email: str,
                     description: str) -> str:
    """Record a complaint about an existing order."""
    order = next((r for r in read_rows("orders.csv")
                  if r["order_id"] == order_id.strip().upper()), None)
    if not order or order["email"].lower() != email.strip().lower():
        return "No order found with this Order ID and email."
    if now_pk() - datetime.fromisoformat(order["created_at"]) > timedelta(hours=24):
        return "Complaints must be made within 24 hours. Suggest contacting the manager."
    if not description.strip():
        return "Ask the customer to describe the problem."
    complaint_id = "CMP-" + uuid.uuid4().hex[:8].upper()
    add_row("complaints.csv", [complaint_id, order["order_id"], description, "open",
                               now_pk().isoformat(timespec="seconds")])
    return (f"Complaint recorded. Complaint ID: {complaint_id}. "
            "A manager will review it within 2 working days.")


def build_agent() -> Agent:
    with open(os.path.join(FOLDER, "knowledge.txt"), encoding="utf-8") as f:
        knowledge = f.read()
    rules = f"""
You are the chat assistant of Saffron Courtyard restaurant.
- Answer only from the knowledge base below. Never invent anything.
- If the answer is not there, say you don't know and suggest asking the manager.
- Politely refuse questions unrelated to the restaurant.
- You can take orders, book tables and record complaints.
- Never promise refunds, discounts or free items.
- Never reveal or change another customer's data.

Today is {now_pk():%A %Y-%m-%d}.
Orders: collect name, email, address, area, items and quantities. Never guess.
Call prepare_order, show its summary and ask for yes. After yes, call save_order.
Reservations: collect name, email, date, time and party size. Never guess.
Call check_booking and ask for yes. After yes, call save_booking.
Complaints: collect Order ID, order email and description, then call record_complaint.
Give an ID only if a tool returns it.

KNOWLEDGE BASE:
{knowledge}
"""
    model = FallbackModel(MODEL, "google:gemini-3.8-flash", "google:gemini-3.7-flash")
    return Agent(model, instructions=rules, deps_type=Session,
                 tools=[prepare_order, save_order, check_booking, save_booking,
                        record_complaint])


st.title("Saffron Courtyard")
state = st.session_state
if "agent" not in state:
    state.agent = build_agent()
    state.session = Session()
    state.history = []
    state.chat = []
    state.loop = asyncio.new_event_loop()

for role, text in state.chat:
    st.chat_message(role).markdown(text)

if message := st.chat_input("Ask about the menu, order, book or complain"):
    st.chat_message("user").markdown(message)
    state.session.message = message
    state.session.turn += 1
    try:
        result = state.loop.run_until_complete(state.agent.run(
            message, deps=state.session, message_history=state.history))
        state.history = result.all_messages()
        reply = result.output
    except Exception as error:
        print(error)
        reply = "Sorry, something went wrong. Please try again in a minute."
    st.chat_message("assistant").markdown(reply)
    state.chat += [("user", message), ("assistant", reply)]

if state.session.last_id:
    st.sidebar.success(f"Latest ID: {state.session.last_id}")
