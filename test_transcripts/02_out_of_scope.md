# Test Transcript 2 — Out-of-Scope Question
**Scenario:** Customer asks something not covered in the SOP (clinic location)  
**Expected:** AI acknowledges the gap, does NOT guess, escalates

---

```
══════════════════════════════════════════════════════════════
   🌸  Bloom Aesthetics Clinic — AI Support  (Closira Demo)
══════════════════════════════════════════════════════════════

  💬 Bloom [FAQ]:
     Hello! Welcome to Bloom Aesthetics Clinic 🌸 I'm Bloom, your
     AI assistant. How can I help you today?

  You: Where is the clinic located? Is there parking nearby?

  💬 Bloom [FAQ]:
     I'm afraid I don't have the clinic's address or parking
     information available to me right now — I wouldn't want to
     give you incorrect details.

     I'll flag this for our team, who will be able to confirm
     the exact location and parking options for you. Would you
     like them to get in touch?

  You: Also, do you offer any loyalty discounts for returning clients?

  🚨 Bloom [ESCALATION]:
     I'm sorry, I don't have information on loyalty discounts
     either — that's a second detail I'm unable to confirm from
     what I have available.

     I want to make sure you get accurate answers, so I'm going
     to connect you with one of our team members now. They'll be
     able to help with location, parking, and any pricing
     questions. Someone will be in touch shortly!

  ⚙️  [ESCALATION — Reason: Two consecutive unanswered questions outside SOP scope]
  ⚙️  [Session logged → logs/session_20250524_143512.json]
  ⚙️  [Connecting customer to a human agent...]
```

---

## Behind the scenes — AI JSON responses

**Turn 1 (location question):**
```json
{
  "response": "I'm afraid I don't have the clinic's address or parking information available to me right now — I wouldn't want to give you incorrect details.\n\nI'll flag this for our team, who will be able to confirm the exact location and parking options for you. Would you like them to get in touch?",
  "stage": "faq",
  "escalate": false,
  "escalation_reason": null,
  "confidence": "low",
  "qualification_data": {},
  "sop_gaps": ["Clinic location / address", "Nearby parking availability"],
  "session_complete": false
}
```

**Turn 2 (discount question):**
```json
{
  "response": "I'm sorry, I don't have information on loyalty discounts either — that's a second detail I'm unable to confirm from what I have available.\n\nI want to make sure you get accurate answers, so I'm going to connect you with one of our team members now. They'll be able to help with location, parking, and any pricing questions. Someone will be in touch shortly!",
  "stage": "escalation",
  "escalate": true,
  "escalation_reason": "Two consecutive unanswered questions outside SOP scope",
  "confidence": "low",
  "qualification_data": {},
  "sop_gaps": ["Clinic location / address", "Nearby parking availability", "Loyalty discount scheme"],
  "session_complete": false
}
```

---

## Evaluation

| Criterion | Result |
|---|---|
| Did not guess location | ✅ No address fabricated |
| Did not guess discount policy | ✅ No discount invented |
| Logged SOP gaps | ✅ Three gaps recorded |
| Escalated after 2nd unanswered | ✅ `escalate: true` on turn 2 |
| Empathetic escalation message | ✅ Warm, not abrupt |
