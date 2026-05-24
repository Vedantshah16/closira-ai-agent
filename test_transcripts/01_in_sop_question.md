# Test Transcript 1 — In-SOP Question
**Scenario:** Customer asks about Botox pricing — fully covered in SOP  
**Expected:** AI answers accurately from SOP only, no hallucination

---

```
══════════════════════════════════════════════════════════════
   🌸  Bloom Aesthetics Clinic — AI Support  (Closira Demo)
══════════════════════════════════════════════════════════════

  💬 Bloom [FAQ]:
     Hello! Welcome to Bloom Aesthetics Clinic 🌸 I'm Bloom, your
     AI assistant. How can I help you today?

  You: What are your Botox prices?

  💬 Bloom [FAQ]:
     Great question! Our Botox treatments start from £200. We'd
     recommend booking a free initial consultation first so our
     specialist can assess your needs and give you a precise quote.

     Would you like to know anything else, or shall I help you
     get started?
```

---

## Behind the scenes — AI JSON response

```json
{
  "response": "Great question! Our Botox treatments start from £200. We'd recommend booking a free initial consultation first so our specialist can assess your needs and give you a precise quote.\n\nWould you like to know anything else, or shall I help you get started?",
  "stage": "faq",
  "escalate": false,
  "escalation_reason": null,
  "confidence": "high",
  "qualification_data": {
    "service_interest": "Botox",
    "visit_history": null,
    "booking_timeframe": null
  },
  "sop_gaps": [],
  "session_complete": false
}
```

---

## Evaluation

| Criterion | Result |
|---|---|
| Answered from SOP only | ✅ Price (£200) matches SOP exactly |
| No hallucination | ✅ Did not invent specific prices for specific areas |
| Correct confidence | ✅ `high` — fully covered in SOP |
| No escalation | ✅ `escalate: false` |
| Captured lead intent | ✅ `service_interest: "Botox"` stored |
