# Hospital AI Patient Assistant (Prototype)

A multilingual (Telugu / Hindi / English) AI agent for hospital patient access —
appointment booking, facility navigation, and symptom triage.

## Demo Features
- 🗣️ Understands & replies in Telugu, Hindi, or English (auto-detects)
- 📅 Books appointments (collects name + mobile, confirms slot, generates token)
- 🏥 Guides patients to OPD, lab, blood bank, pharmacy, emergency
- 🩺 Basic symptom triage (routes to correct department — no diagnosis)
- 🚨 Emergency detection (escalates to Emergency + 108)

## Run the Prototype (free, local)

```bash
pip install -r requirements.txt

# Free local model (no cost, hospital-friendly for data privacy):
ollama pull llama3.2
uvicorn app.server:app --reload --port 8000

# Open http://localhost:8000
```

For better Telugu/Hindi quality, use OpenAI:
```bash
set LLM_BACKEND=openai
set OPENAI_API_KEY=sk-...
uvicorn app.server:app --reload --port 8000
```

## Demo Script (show to clinic)
1. Type (Telugu): "నాకు గుండె డాక్టర్ అపాయింట్మెంట్ కావాలి"
2. Agent asks for name + mobile
3. Provide: "రాజేష్, 9876543210"
4. Agent confirms a cardiology slot + generates a token
5. Try English: "Where is the blood bank?"
6. Try emergency: "chest pain" → agent escalates

## Architecture
```
Patient (Telugu/Hindi/English)
        ↓
   Web Chat UI
        ↓
   FastAPI server
        ↓
   Agent (LLM: Ollama local OR OpenAI)
        ↓
   Hospital data (doctors, slots, facilities)
        ↓
   Reply in patient's language + booking token
```

## Tech Stack
Python, FastAPI, Ollama (local LLM) / OpenAI, JSON data store

## Roadmap (post-pilot)
- WhatsApp/SMS confirmations (Twilio)
- Voice interface (speech-to-text + text-to-speech)
- ABHA/QR registration integration
- Real hospital database integration
- Multi-hospital platform
