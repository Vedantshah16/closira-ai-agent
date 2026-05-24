# Closira AI Customer Support Workflow
**Demo Business:** Bloom Aesthetics Clinic  
**Author:** Vedant Shah  
**Assignment:** Closira AI Engineering Intern — Take-Home Task

---

## Overview

A Python CLI application that simulates an AI-powered customer support agent handling inbound enquiries for a small aesthetics clinic. Built on the Groq API (Llama 3.3 70B), the workflow covers four stages in a single session:

| Stage | What it does |
|---|---|
| **FAQ Answering** | Answers questions strictly from the SOP — no hallucination |
| **Lead Qualification** | Collects service interest, visit history, and booking timeframe |
| **Escalation Detection** | Flags complaints, medical questions, pricing negotiation, or out-of-scope queries |
| **Conversation Summary** | Generates a structured handoff summary at session end |

---

## Quick Start

### 1. Clone / download

```bash
git clone https://github.com/yourusername/closira-ai-agent.git
cd closira-ai-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

**Requirements:**
- Python 3.9+
- `groq>=0.11.0`

### 3. Set your API key

```bash
export GROQ_API_KEY=your_groq_api_key_here
```

Get a free key at [console.groq.com/keys](https://console.groq.com/keys).

### 4. Run the workflow

```bash
python main.py
```

---

## Project Structure

```
closira-ai-agent/
├── main.py                         # Core workflow (all 4 stages)
├── requirements.txt
├── prompt_design.md                # System prompt + design decisions
├── README.md
├── logs/                           # Auto-created; session JSON logs saved here
└── test_transcripts/
    ├── 01_in_sop_question.md       # Botox price query — in-SOP
    ├── 02_out_of_scope.md          # Location / discount — not in SOP
    ├── 03_escalation_trigger.md    # Angry customer + medical question
    ├── 04_lead_qualification.md    # Full 3-question qualification flow
    └── 05_conversation_summary.md  # Mixed session with structured summary
```

---

## SOP Data

The AI operates exclusively on the following clinic data (embedded in `main.py`):

| Field | Value |
|---|---|
| Business | Bloom Aesthetics Clinic |
| Hours | Mon–Sat, 9 AM – 7 PM |
| Botox | from £200 |
| Dermal Fillers | from £250 |
| Consultation | Free |
| Booking channels | WhatsApp, website |
| Cancellation | 24 hours notice required |
| Escalate if | Complaint, medical question, pricing negotiation, 2+ unanswered questions |

Any question outside this data triggers an acknowledgement of the gap and, if it happens twice, an escalation to a human agent.

---

## How It Works

### Stage Flow

```
Customer message
      │
      ▼
 [Stage: FAQ] ──── 1–2 turns ────▶ [Stage: QUALIFICATION]
      │                                       │
      │                                       │ 3 questions collected
      │                                       ▼
      ├── Escalation trigger ──────────▶ [ESCALATION] ──▶ Log + exit
      │
      └── Customer says bye ────────────▶ [SUMMARY] ──▶ Log + exit
```

### Structured AI Output

Every Groq response is a JSON object parsed by the Python layer:

```json
{
  "response": "Message shown to customer",
  "stage": "faq | qualification | escalation | summary",
  "escalate": false,
  "escalation_reason": null,
  "confidence": "high | medium | low",
  "qualification_data": {
    "service_interest": "Botox",
    "visit_history": "First-time visitor",
    "booking_timeframe": "Within 2 weeks"
  },
  "sop_gaps": [],
  "session_complete": false
}
```

### Session Logs

Every session is saved to `logs/session_<timestamp>.json` with:
- Full message history
- Escalation flag and reason
- All qualification data collected
- SOP gaps encountered
- Per-turn event log with timestamps

---

## Escalation Triggers

| Trigger | Detection |
|---|---|
| Complaint / anger | Model sentiment detection → `escalate: true` |
| Medical question | Model category detection → `escalate: true` |
| Pricing negotiation | Model intent detection → `escalate: true` |
| 2+ unanswered questions | Python counter (`unanswered_count >= 2`) |
| Explicit human request | Model phrase detection → `escalate: true` |
| Internal/API error | Try/catch fallback → forced escalation |

---

## Model

Uses `llama-3.3-70b-versatile` via Groq. This can be changed in `main.py`:

```python
model="llama-3.3-70b-versatile"
```

---

## Trade-offs and Known Limitations

| Item | Notes |
|---|---|
| CLI only | No WhatsApp/web UI. In production, `process_turn()` would sit behind a webhook. |
| SOP in system prompt | Works for small SOPs (<2,000 tokens). Large SOPs would benefit from RAG. |
| No persistent memory | Sessions are stateless between runs. Each run starts fresh. |
| JSON parsing | ~99% reliable with Llama 3.3 70B + Groq JSON mode. A fallback error handler covers edge cases. |
| No real sentiment model | Sentiment detection is handled by the model's NLU in-prompt, not a dedicated classifier. |

---

## Running the Test Scenarios

The `test_transcripts/` folder contains pre-written transcripts showing the expected AI behaviour for all five required scenarios. To reproduce them interactively, run `main.py` and follow the input shown in each transcript.
