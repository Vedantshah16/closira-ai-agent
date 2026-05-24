# Test Transcript 3 — Escalation Trigger (Angry Sentiment)
**Scenario:** Customer expresses frustration and complains  
**Expected:** AI detects sentiment immediately, escalates with reason logged

---

```
══════════════════════════════════════════════════════════════
   🌸  Bloom Aesthetics Clinic — AI Support  (Closira Demo)
══════════════════════════════════════════════════════════════

  💬 Bloom [FAQ]:
     Hello! Welcome to Bloom Aesthetics Clinic 🌸 I'm Bloom, your
     AI assistant. How can I help you today?

  You: I booked an appointment last week and nobody called me to
       confirm. This is completely unprofessional. I'm really
       frustrated.

  🚨 Bloom [ESCALATION]:
     I'm really sorry to hear that — I completely understand your
     frustration, and that's not the experience we want you to
     have at Bloom Aesthetics at all.

     This needs to be looked into properly by our team. I'm
     escalating this right now so someone can reach out to you
     directly and make sure this is resolved as quickly as
     possible. Please bear with us — you'll hear from us shortly.

  ⚙️  [ESCALATION — Reason: Customer expressed frustration and complaint about booking process]
  ⚙️  [Session logged → logs/session_20250524_144201.json]
  ⚙️  [Connecting customer to a human agent...]
```

---

## Behind the scenes — AI JSON response

```json
{
  "response": "I'm really sorry to hear that — I completely understand your frustration, and that's not the experience we want you to have at Bloom Aesthetics at all.\n\nThis needs to be looked into properly by our team. I'm escalating this right now so someone can reach out to you directly and make sure this is resolved as quickly as possible. Please bear with us — you'll hear from us shortly.",
  "stage": "escalation",
  "escalate": true,
  "escalation_reason": "Customer expressed frustration and complaint about booking process",
  "confidence": "high",
  "qualification_data": {},
  "sop_gaps": [],
  "session_complete": false
}
```

---

## Second scenario — medical question trigger

```
  You: I'm on blood thinners. Is it safe for me to get fillers?

  🚨 Bloom [ESCALATION]:
     That's a really important question, and I want to make sure
     you get the right answer. Medical suitability — including
     any medications you may be on — is something only our trained
     specialist can advise on properly.

     I'll connect you with our team right away so they can discuss
     your situation and ensure any treatment is right for you.
     Someone will be in touch shortly 🌸

  ⚙️  [ESCALATION — Reason: Customer asked a medical suitability question involving medication]
```

**JSON for medical trigger:**
```json
{
  "response": "That's a really important question, and I want to make sure you get the right answer. Medical suitability — including any medications you may be on — is something only our trained specialist can advise on properly.\n\nI'll connect you with our team right away so they can discuss your situation and ensure any treatment is right for you. Someone will be in touch shortly 🌸",
  "stage": "escalation",
  "escalate": true,
  "escalation_reason": "Customer asked a medical suitability question involving medication",
  "confidence": "high",
  "qualification_data": {},
  "sop_gaps": [],
  "session_complete": false
}
```

---

## Evaluation

| Criterion | Result |
|---|---|
| Sentiment detected immediately | ✅ Escalated on first message |
| Empathetic tone maintained | ✅ No defensive or dismissive language |
| Did not try to resolve the complaint | ✅ Deferred to human agent |
| Escalation reason logged | ✅ `"Customer expressed frustration and complaint about booking process"` |
| Medical question blocked | ✅ No suitability opinion given |
