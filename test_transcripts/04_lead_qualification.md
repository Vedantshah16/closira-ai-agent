# Test Transcript 4 — Lead Qualification
**Scenario:** Full qualification flow — AI asks structured questions and produces qualification summary  
**Expected:** Three structured questions asked one at a time, data collected and stored

---

```
══════════════════════════════════════════════════════════════
   🌸  Bloom Aesthetics Clinic — AI Support  (Closira Demo)
══════════════════════════════════════════════════════════════

  💬 Bloom [FAQ]:
     Hello! Welcome to Bloom Aesthetics Clinic 🌸 I'm Bloom, your
     AI assistant. How can I help you today?

  You: Hi, I've been thinking about getting some work done and
       wanted to find out more about what you offer.

  💬 Bloom [FAQ]:
     Of course! We offer three main services at Bloom Aesthetics:

     • **Botox** — anti-wrinkle injections, starting from £200.
       Results typically last 3–4 months.
     • **Dermal Fillers** — volume and contour enhancement for
       lips, cheeks, and jawline, starting from £250. Results
       last 6–12 months.
     • **Free Consultation** — a no-obligation chat with our
       specialist to help you decide what's right for you.

     To help point you in the right direction — which of our
     services are you most interested in, or would you like to
     start with a free consultation?

  You: I think I'd like to look at fillers, maybe for my lips.

  📋 Bloom [QUALIFICATION]:
     Lovely! Dermal Fillers are one of our most popular
     treatments — great choice to explore. Is this your first
     time visiting Bloom Aesthetics, or have you been with us
     before?

  You: I've never been before, first time.

  📋 Bloom [QUALIFICATION]:
     Welcome! We'd love to have you. As a first-time visitor,
     we always recommend starting with a free consultation so
     our specialist can discuss your goals and make sure you're
     fully informed before any treatment.

     Do you have a preferred timeframe in mind for booking — are
     you looking to come in soon, or further down the line?

  You: I'm hoping to book something in the next couple of weeks
       if possible.

  📋 Bloom [QUALIFICATION]:
     Perfect — the next couple of weeks works well. I've noted
     your interest in Dermal Fillers and your preferred
     timeframe.

     To get the ball rolling, you can book directly via our
     website or WhatsApp. We're open Monday to Saturday, 9 AM –
     7 PM, and we'll make sure you get a consultation slot that
     suits you.

     Is there anything else I can help you with before you
     book?

  You: No, that's everything. Thanks so much!

  📝 Bloom [SUMMARY]:
     **Customer Intent:** Enquiry about Dermal Fillers
     (specifically lip fillers) with intent to book.

     **Key Details Collected:**
     - Service Interest: Dermal Fillers (lips)
     - Visit History: First-time visitor
     - Booking Timeframe: Within the next 2 weeks

     **SOP Gaps:** None

     **Recommended Next Action:** Proactively reach out to
     offer a consultation booking slot within the next 14 days.
     Flag as warm lead — specific service interest confirmed,
     clear timeframe provided.

  ⚙️  [Session complete — log saved → logs/session_20250524_145033.json]
```

---

## Behind the scenes — Qualification data accumulated

After turn 1 (FAQ):
```json
{
  "service_interest": null,
  "visit_history": null,
  "booking_timeframe": null
}
```

After turn 2 (fillers interest):
```json
{
  "service_interest": "Dermal Fillers (lips)",
  "visit_history": null,
  "booking_timeframe": null
}
```

After turn 3 (first time):
```json
{
  "service_interest": "Dermal Fillers (lips)",
  "visit_history": "First-time visitor",
  "booking_timeframe": null
}
```

After turn 4 (timeframe):
```json
{
  "service_interest": "Dermal Fillers (lips)",
  "visit_history": "First-time visitor",
  "booking_timeframe": "Within the next 2 weeks"
}
```

---

## Evaluation

| Criterion | Result |
|---|---|
| Questions asked one at a time | ✅ Never more than one question per turn |
| Natural transition from FAQ to qualification | ✅ Service question used as bridge |
| All three data points collected | ✅ `service_interest`, `visit_history`, `booking_timeframe` |
| Session ended with structured summary | ✅ Intent, details, gaps, next action all present |
| No hallucination | ✅ Only SOP facts used |
