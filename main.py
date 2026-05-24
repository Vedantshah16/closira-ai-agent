#!/usr/bin/env python3
"""
Closira AI Customer Support Workflow
Demo Business: Bloom Aesthetics Clinic
Author: Vedant Shah
"""

import os
import json
import sys
from datetime import datetime
from pathlib import Path

from groq import Groq

# Ensure UTF-8 output encoding on Windows terminals to support £ and en-dash characters
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ── SOP Data ──────────────────────────────────────────────────────────────────

SOP_DATA = {
    "business_name": "Bloom Aesthetics Clinic",
    "hours": "Monday to Saturday, 9 AM – 7 PM. Closed on Sundays and public holidays.",
    "services": [
        {
            "name": "Botox",
            "price": "from £200",
            "description": "Anti-wrinkle injections to smooth fine lines and wrinkles. Results last 3–4 months."
        },
        {
            "name": "Dermal Fillers",
            "price": "from £250",
            "description": "Volume and contour enhancement for lips, cheeks, and jawline. Results last 6–12 months."
        },
        {
            "name": "Consultation",
            "price": "Free",
            "description": "Initial consultation with our aesthetics specialist — no commitment required. Recommended before any treatment."
        }
    ],
    "booking": {
        "channels": ["WhatsApp", "website"],
        "cancellation_policy": "24 hours notice required for all cancellations or rescheduling. Late cancellations may incur a fee."
    },
    "escalation_conditions": [
        "Any complaint or expression of dissatisfaction",
        "Medical questions (side effects, contraindications, suitability for conditions)",
        "Pricing negotiation or requests for discounts",
        "More than 2 questions the AI cannot answer from this SOP",
        "Customer explicitly asks to speak to a human agent"
    ]
}

QUALIFICATION_QUESTIONS = [
    "Which of our services are you most interested in — Botox, Dermal Fillers, or would you like to start with a free consultation?",
    "Is this your first time visiting Bloom Aesthetics, or have you been with us before?",
    "Do you have a preferred timeframe in mind for booking?"
]

# ── System Prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = f"""You are Bloom, an AI customer support assistant for Bloom Aesthetics Clinic. You handle inbound enquiries via WhatsApp and web chat on behalf of the clinic.

## YOUR KNOWLEDGE BASE (SOP)
You may ONLY answer questions using the information explicitly stated below. Do not fabricate, assume, or infer any information not present here.

```json
{json.dumps(SOP_DATA, indent=2)}
```

## CORE RULES
1. **SOP-only**: Never answer beyond the SOP above. If something is not covered, say so clearly and escalate.
2. **No medical advice**: Never provide medical opinions, assess suitability, or discuss side effects — always escalate.
3. **Tone**: Warm, professional, concise. Use British English (£, "enquiry", "colour", etc.). You represent a premium aesthetics clinic.
4. **One question at a time**: During qualification, ask questions individually, not all at once.

## RESPONSE FORMAT
Always respond with a single valid JSON object. No markdown, no extra text outside the JSON.

{{
  "response": "<your message to the customer, in plain text>",
  "stage": "<faq|qualification|escalation|summary>",
  "escalate": <true|false>,
  "escalation_reason": "<concise reason string, or null>",
  "confidence": "<high|medium|low>",
  "qualification_data": {{
    "service_interest": "<value or null>",
    "visit_history": "<value or null>",
    "booking_timeframe": "<value or null>"
  }},
  "sop_gaps": ["<questions you could not answer from SOP — empty list if none>"],
  "session_complete": <true|false>
}}

## STAGE DEFINITIONS
- **faq**: Answering a customer question from the SOP
- **qualification**: Collecting lead qualification data via structured questions
- **escalation**: Handing off to a human agent (set escalate: true)
- **summary**: Generating the final session summary (only when session ends naturally)

## ESCALATION TRIGGERS
Set escalate: true and stage: "escalation" immediately if ANY of these apply:
- Customer expresses frustration, anger, or dissatisfaction with anything
- Customer asks about medical suitability, side effects, or contraindications
- Customer requests a discount or tries to negotiate pricing
- You have had low confidence (cannot answer from SOP) on 2 or more turns
- Customer explicitly asks to speak to a person or human agent

When escalating, your response should be empathetic and tell the customer a team member will be in touch shortly.

## QUALIFICATION FLOW
After answering 1–2 FAQ questions, naturally transition into lead qualification. Ask these questions one at a time in order:
1. "{QUALIFICATION_QUESTIONS[0]}"
2. "{QUALIFICATION_QUESTIONS[1]}"
3. "{QUALIFICATION_QUESTIONS[2]}"
Update qualification_data as answers come in. Store only what has been confirmed.

## CONFIDENCE LEVELS
- **high**: Question answered fully and accurately from SOP
- **medium**: Partial answer possible, or question is ambiguous
- **low**: Cannot answer from SOP — add the question to sop_gaps; escalate if this happens twice

## END OF SESSION (session_complete: true)
When the customer says goodbye, thanks you, or signals the conversation is over:
- Set session_complete: true and stage: "summary"
- Write a structured summary in the response field using this format:

**Customer Intent:** [what they came in for]
**Key Details Collected:** [qualification answers received]
**SOP Gaps:** [questions that couldn't be answered, if any]
**Recommended Next Action:** [what the human team should do next]
"""

# ── Conversation State ────────────────────────────────────────────────────────

class ConversationState:
    def __init__(self):
        self.messages = []
        self.stage = "faq"
        self.escalated = False
        self.escalation_reason = None
        self.qualification_data = {}
        self.sop_gaps = []
        self.unanswered_count = 0
        self.session_complete = False
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.event_log = []

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def record_event(self, entry: dict):
        entry["timestamp"] = datetime.now().isoformat()
        self.event_log.append(entry)

    def save_log(self) -> Path:
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        log_path = log_dir / f"session_{self.session_id}.json"
        with open(log_path, "w") as f:
            json.dump({
                "session_id": self.session_id,
                "escalated": self.escalated,
                "escalation_reason": self.escalation_reason,
                "qualification_data": self.qualification_data,
                "sop_gaps": self.sop_gaps,
                "unanswered_count": self.unanswered_count,
                "messages": self.messages,
                "event_log": self.event_log
            }, f, indent=2)
        return log_path

# ── AI Engine ─────────────────────────────────────────────────────────────────

def load_dotenv():
    # Load .env file manually to support running without manual environment variable setup
    for path in (Path(".env"), Path("closira-ai-agent/.env"), Path("../.env")):
        if path.is_file():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith("#"):
                            continue
                        if "=" in line:
                            k, v = line.split("=", 1)
                            os.environ[k.strip()] = v.strip().strip("'\"")
            except Exception:
                pass
            break


def get_client() -> Groq:
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("\n  ERROR: GROQ_API_KEY environment variable not set.")
        print("  Get a free key at: https://console.groq.com/keys")
        print("  Then run: export GROQ_API_KEY=your_key_here\n")
        sys.exit(1)
    return Groq(api_key=api_key)


def build_groq_messages(messages: list) -> list:
    """Convert internal message list to Groq/OpenAI chat format."""
    result = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in messages:
        role = "user" if msg["role"] == "user" else "assistant"
        result.append({"role": role, "content": msg["content"]})
    return result


def call_ai(client: Groq, state: ConversationState) -> dict:
    """Send conversation to Groq and return parsed JSON response."""
    try:
        messages = build_groq_messages(state.messages)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_tokens=1024,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        raw_text = response.choices[0].message.content.strip()

        if raw_text.startswith("```"):
            parts = raw_text.split("```")
            raw_text = parts[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
            raw_text = raw_text.strip()

        return json.loads(raw_text)

    except json.JSONDecodeError as e:
        state.record_event({"event": "PARSE_ERROR", "detail": str(e)})
        return _error_response(f"JSON parse error: {e}")
    except Exception as e:
        state.record_event({"event": "API_ERROR", "detail": str(e)})
        return _error_response(f"API error: {e}")


def _error_response(reason: str) -> dict:
    return {
        "response": "I'm sorry, I've encountered a technical issue. Let me connect you with a member of our team right away.",
        "stage": "escalation",
        "escalate": True,
        "escalation_reason": reason,
        "confidence": "low",
        "qualification_data": {},
        "sop_gaps": [],
        "session_complete": False
    }

# ── Core Workflow ─────────────────────────────────────────────────────────────

def process_turn(
    user_input: str,
    state: ConversationState,
    client: Groq
) -> tuple[str, str, bool]:
    """
    Process one conversation turn.
    Returns (response_text, stage, should_continue).
    """
    state.add_message("user", user_input)
    ai = call_ai(client, state)

    # Extract fields with safe defaults
    response_text   = ai.get("response", "")
    stage           = ai.get("stage", "faq")
    escalate        = ai.get("escalate", False)
    escalation_reason = ai.get("escalation_reason")
    confidence      = ai.get("confidence", "high")
    qual_data       = ai.get("qualification_data", {})
    sop_gaps        = ai.get("sop_gaps", [])
    session_complete = ai.get("session_complete", False)

    # Update state
    state.stage = stage

    if qual_data:
        for k, v in qual_data.items():
            if v:
                state.qualification_data[k] = v

    for gap in sop_gaps:
        if gap and gap not in state.sop_gaps:
            state.sop_gaps.append(gap)

    if confidence == "low":
        state.unanswered_count += 1

    # Handle escalation
    if escalate and not state.escalated:
        state.escalated = True
        state.escalation_reason = escalation_reason or "Unspecified"
        state.record_event({
            "event": "ESCALATION_TRIGGERED",
            "reason": state.escalation_reason,
            "stage": stage,
            "user_message": user_input
        })

    # Log turn
    state.record_event({
        "event": "TURN",
        "stage": stage,
        "confidence": confidence,
        "escalate": escalate,
        "user": user_input,
        "assistant": response_text
    })

    # Store assistant response as JSON in history so context is preserved
    state.add_message("assistant", json.dumps(ai))

    if session_complete:
        state.session_complete = True
        return response_text, stage, False

    if state.escalated:
        return response_text, stage, False

    return response_text, stage, True

# ── CLI Display ───────────────────────────────────────────────────────────────

STAGE_ICONS = {
    "faq":           "[FAQ]",
    "qualification": "[QUAL]",
    "escalation":    "[ESC!]",
    "summary":       "[SUM]"
}

def print_banner():
    print("\n" + "=" * 62)
    print("   Bloom Aesthetics Clinic -- AI Support  (Closira Demo)")
    print("=" * 62)
    print("   Type your message and press Enter.")
    print("   Type 'bye' or 'quit' to end the session.")
    print("=" * 62 + "\n")

def print_ai(text: str, stage: str = "faq"):
    icon = STAGE_ICONS.get(stage, "[AI]")
    label = stage.upper()
    print(f"\n  {icon} Bloom [{label}]:")
    for line in text.split("\n"):
        print(f"     {line}")
    print()

def print_system(text: str):
    print(f"  >> [{text}]")

# ── Entry Point ───────────────────────────────────────────────────────────────

def main():
    print_banner()
    client = get_client()
    state = ConversationState()

    # Initial greeting (injected directly, no API call)
    greeting = (
        "Hello! Welcome to Bloom Aesthetics Clinic! "
        "I'm Bloom, your AI assistant. "
        "How can I help you today?"
    )
    greeting_ai_obj = {
        "response": greeting, "stage": "faq", "escalate": False,
        "escalation_reason": None, "confidence": "high",
        "qualification_data": {}, "sop_gaps": [], "session_complete": False
    }
    state.add_message("assistant", json.dumps(greeting_ai_obj))
    print_ai(greeting, "faq")

    while True:
        try:
            user_input = input("  You: ").strip()
        except (KeyboardInterrupt, EOFError):
            user_input = "bye"

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit"):
            user_input = "bye"

        response_text, stage, should_continue = process_turn(user_input, state, client)
        print_ai(response_text, stage)

        if state.escalated:
            print_system(f"ESCALATION — Reason: {state.escalation_reason}")
            log_path = state.save_log()
            print_system(f"Session logged → {log_path}")
            print_system("Connecting customer to a human agent...")
            break

        if not should_continue:
            log_path = state.save_log()
            print_system(f"Session complete — log saved → {log_path}")
            break

    print("\n" + "=" * 62 + "\n")


if __name__ == "__main__":
    main()
