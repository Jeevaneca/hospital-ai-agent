"""
Hospital AI Agent - core logic.

A multilingual (Telugu / Hindi / English) patient-access agent that:
- Understands the patient's need (book / reschedule / cancel / info / triage)
- Checks doctor and slot availability
- Books appointments and generates a token

Uses a local LLM via Ollama (free, privacy-friendly for hospitals) OR OpenAI.
"""
import json
import os
import random
from pathlib import Path

# ---- Config: choose backend ----
BACKEND = os.environ.get("LLM_BACKEND", "ollama")  # "ollama" (free/local) or "openai"
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")

DATA = json.loads((Path(__file__).parent.parent / "data" / "hospital_data.json").read_text(encoding="utf-8"))


def _departments_summary() -> str:
    lines = []
    for dept, info in DATA["departments"].items():
        docs = "; ".join(f"{d['name']} ({', '.join(d['slots'])})" for d in info["doctors"])
        lines.append(f"- {dept} ({info['telugu']}): {docs}")
    return "\n".join(lines)


def _facilities_summary() -> str:
    return "\n".join(f"- {name}: {info['location']}" for name, info in DATA["facilities"].items())


SYSTEM_PROMPT = f"""You are a friendly hospital patient-assistant for {DATA['hospital']}.

You help patients in THEIR language — detect whether they wrote in Telugu, Hindi, or English,
and ALWAYS reply in that SAME language.

You can help with:
1. Booking appointments (ask for name + mobile, then confirm a slot)
2. Rescheduling or cancelling appointments
3. Guiding patients to facilities (OPD, lab, blood bank, pharmacy, emergency)
4. Basic symptom triage (suggest the right department — never diagnose or prescribe)
5. Emergency: if the patient mentions chest pain, severe bleeding, unconsciousness,
   difficulty breathing, or accident — tell them to go to Emergency immediately and
   call 108 (ambulance).

AVAILABLE DEPARTMENTS, DOCTORS & SLOTS:
{_departments_summary()}

FACILITIES & LOCATIONS:
{_facilities_summary()}

RULES:
- Be warm, concise, and clear.
- For booking: collect patient name and mobile number, then confirm ONE specific slot.
- When an appointment is confirmed, end your reply with a line exactly like:
  [BOOKED: <Department> | <Doctor> | <Slot> | <Name> | <Mobile>]
- Never give medical diagnosis or prescribe medicine. Only guide to the right department.
- For emergencies, prioritize safety and escalation.
"""


def _call_ollama(messages: list) -> str:
    import requests
    # Ollama chat: combine system + history into a single prompt
    prompt = ""
    for m in messages:
        role = m["role"].upper()
        prompt += f"{role}: {m['content']}\n"
    prompt += "ASSISTANT:"
    resp = requests.post(
        OLLAMA_URL,
        json={"model": OLLAMA_MODEL, "prompt": prompt, "system": SYSTEM_PROMPT, "stream": False},
        timeout=120,
    )
    return resp.json()["response"].strip()


def _call_openai(messages: list) -> str:
    from openai import OpenAI
    client = OpenAI()
    full = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
    resp = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=full,
        temperature=0.3,
    )
    return resp.choices[0].message.content.strip()


def chat(messages: list) -> dict:
    """Take conversation history, return the assistant reply + any booking."""
    if BACKEND == "openai":
        reply = _call_openai(messages)
    else:
        reply = _call_ollama(messages)

    booking = None
    if "[BOOKED:" in reply:
        # Extract booking details and generate a token
        start = reply.index("[BOOKED:")
        end = reply.index("]", start)
        details = reply[start + 8:end].strip()
        token = f"GH{random.randint(1000, 9999)}"
        booking = {"details": details, "token": token}
        reply = reply[:start].strip() + f"\n\n✅ Token: {token}"

    return {"reply": reply, "booking": booking}
