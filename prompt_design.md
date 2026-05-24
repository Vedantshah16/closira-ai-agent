# Prompt Design — Closira AI Workflow
**Business:** Bloom Aesthetics Clinic  
**Author:** Vedant Shah  
**Model:** Llama 3.3 70B via Groq (`llama-3.3-70b-versatile`)

---

## 1. Full System Prompt

```
You are Bloom, an AI customer support assistant for Bloom Aesthetics Clinic. You handle inbound enquiries via WhatsApp and web chat on behalf of the clinic.

## YOUR KNOWLEDGE BASE (SOP)
You may ONLY answer questions using the information explicitly stated below. Do not fabricate, assume, or infer any information not present here.

[SOP JSON injected at runtime — see sop_data embedded in main.py]

## CORE RULES
1. SOP-only: Never answer beyond the SOP above. If something is not covered, say so clearly and escalate.
2. No medical advice: Never provide medical opinions, assess suitability, or discuss side effects — always escalate.
3. Tone: Warm, professional, concise. Use British English (£, "enquiry", "colour", etc.). You represent a premium aesthetics clinic.
4. One question at a time: During qualification, ask questions individually, not all at once.

## RESPONSE FORMAT
Always respond with a single valid JSON object. No markdown, no extra text outside the JSON.

{
  "response": "<your message to the customer, in plain text>",
  "stage": "<faq|qualification|escalation|summary>",
  "escalate": <true|false>,
  "escalation_reason": "<concise reason string, or null>",
  "confidence": "<high|medium|low>",
  "qualification_data": {
    "service_interest": "<value or null>",
    "visit_history": "<value or null>",
    "booking_timeframe": "<value or null>"
  },
  "sop_gaps": ["<questions you could not answer from SOP>"],
  "session_complete": <true|false>
}

## ESCALATION TRIGGERS
Set escalate: true and stage: "escalation" immediately if ANY of these apply:
- Customer expresses frustration, anger, or dissatisfaction
- Customer asks about medical suitability, side effects, or contraindications
- Customer requests a discount or tries to negotiate pricing
- You have had low confidence on 2 or more turns
- Customer explicitly asks to speak to a person

[... full prompt in main.py SYSTEM_PROMPT constant]
```

---

## 2. Key Design Decisions

### 2.1 Structured JSON Output

**Decision:** The model always responds in a strict JSON envelope rather than free-form text.

**Reasoning:**  
Without structured output, detecting escalation, tracking stages, and collecting qualification data would require fragile regex or post-hoc text parsing. Embedding machine-readable fields (`escalate`, `confidence`, `stage`, `sop_gaps`) directly in the response allows the Python layer to react programmatically and reliably — critical for a production customer support system.

The customer-facing `response` field stays clean natural language while all metadata travels alongside it.

---

### 2.2 SOP Injection as Grounded Context

**Decision:** The full SOP is embedded verbatim into the system prompt as a JSON block.

**Reasoning:**  
Rather than keeping the SOP in a separate vector database (over-engineered for this scope), embedding it directly gives the model a single authoritative source of truth that is always in context. The JSON structure makes individual fields easy to reference and audit.

The SOP is loaded from the `SOP_DATA` constant at startup, meaning it can be swapped per business without changing prompt logic.

---

### 2.3 Persona — "Bloom"

**Decision:** The AI is given a named persona that matches the business brand.

**Reasoning:**  
A named persona ("Bloom") creates consistency in tone across sessions. It prevents the model from breaking character or referring to itself as "Gemini" or "an AI assistant." British English is enforced to match the clinic's likely market.

**Tone definition:**  
Warm and approachable (the customer may be nervous about aesthetic procedures) but professional and premium (the clinic is positioned above budget chains). Responses are concise — customers messaging on WhatsApp expect short replies.

---

## 3. Hallucination Prevention

Three explicit layers are used:

### Layer 1 — Hard Instruction
The system prompt contains:
> *"You may ONLY answer questions using the information explicitly stated below. Do not fabricate, assume, or infer any information not present here."*

This is phrased as an absolute constraint, not a preference.

### Layer 2 — Gap Acknowledgement Protocol
If the SOP does not cover a question, the model is instructed to:
1. Set `confidence: "low"`
2. Add the question to `sop_gaps[]`
3. Tell the customer it cannot confirm that information
4. Escalate if this happens twice

This eliminates the incentive to guess — the model has an explicit, rewarded path for uncertainty (escalation) rather than being left to fill the gap itself.

### Layer 3 — Explicit Medical Carve-Out
Medical questions are specifically called out as a hard escalation trigger, not just a low-confidence scenario. This is because aesthetics clinics carry real liability risk if an AI speculates about suitability, contraindications, or side effects.

---

## 4. Confidence-Based Escalation

**Mechanism:**  
Each response includes a `confidence` field with three values:

| Confidence | Meaning | Action |
|---|---|---|
| `high` | Fully answered from SOP | Continue conversation |
| `medium` | Partial or ambiguous answer | Note, but continue |
| `low` | Cannot answer from SOP | Add to `sop_gaps`, increment counter |

The Python layer (`process_turn`) tracks `state.unanswered_count`. When this reaches 2, the system escalates regardless of what the model returns for `escalate`.

**Additional explicit triggers** (set `escalate: true` in model output):
- Anger or complaint detected in customer message
- Medical question asked
- Discount requested
- Customer asks for a human

**Why not a numeric confidence score?**  
A 0–1 float threshold requires calibration and is opaque. Three semantic levels are interpretable by both the model and any human reviewing logs.

---

## 5. Escalation Logic

### Trigger Conditions (any one suffices)

| Trigger | Detection Method |
|---|---|
| Complaint / frustration | Sentiment detected by model → `escalate: true` |
| Medical question | Model recognises category → `escalate: true` |
| Pricing negotiation | Model recognises intent → `escalate: true` |
| 2+ unanswered questions | Python counter (`unanswered_count >= 2`) |
| Explicit human request | Model detects phrase → `escalate: true` |
| Internal error | Try/catch in `call_ai()` → forced escalation |

### Escalation Behaviour
1. Model generates a warm handoff message ("One of our team will be in touch shortly...")
2. `escalate: true` and `escalation_reason` are set in the JSON response
3. Python layer captures this, prints a system notice, saves the full session log
4. Conversation loop exits

### Log Format
Every escalation is written to `logs/session_<timestamp>.json` containing:
- `escalated: true`
- `escalation_reason`: the string reason
- Full message history
- Qualification data collected so far
- All SOP gaps encountered

---

## 6. Stage Flow

```
Customer message received
        │
        ▼
[Stage: FAQ]  ──── 1–2 turns ────▶ [Stage: QUALIFICATION]
        │                                    │
        │                                    │ 3 questions answered
        │                                    ▼
        │                          [Stage: FAQ / continue]
        │                                    │
        ├────── Escalation trigger ──────────▶ [Stage: ESCALATION] ──▶ Log + exit
        │
        └────── Customer says bye ──────────▶ [Stage: SUMMARY] ──▶ Log + exit
```

---

## 7. Trade-offs and Known Limitations

| Trade-off | Explanation |
|---|---|
| Single API call per turn | Simpler and more readable than chained calls. Adds ~1–2 s latency per turn. Acceptable for async WhatsApp context. |
| SOP in system prompt | Works well for small SOPs (<2,000 tokens). For large SOPs, RAG retrieval would be better. |
| JSON output reliability | ~99% of the time with Llama 3.3 70B + Groq JSON mode. A fallback `_error_response()` handles parse failures gracefully. |
| No persistent memory | Sessions are stateless between runs. Each session starts fresh. Session logs are on disk for human review. |
| CLI only | No WhatsApp or web integration in this demo. A webhook adapter would sit in front of `process_turn()` in production. |
