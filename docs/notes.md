# Build notes

## Requirements from the client brief and kick-off call

- Contact every NDR customer within 30 minutes of the failed attempt.
- Poll the NDR feed. The webhook drops events, so it can only be an extra trigger.
- The TMS allows 30 requests per minute per key and returns random 500s.
- Send an `Idempotency-Key` on every write. The TMS only deduplicates when the header is present.
- Re-attempts: today to 3 days ahead (IST), never Sunday, in the morning, afternoon or evening.
- Check the pincode endpoint before writing an address.
- "I never ordered this": if the customer insists, mark RTO and do not argue.
- COD not ready: switch to prepaid. The TMS sends the payment link.
- No reply: one reminder, then hand over to the ops desk.
- STOP: call the opt-out endpoint and never message the customer again.
- Never promise refunds, discounts or free delivery.
- No customer phone numbers or addresses in third-party AI logs.
- Report the cost per rescued shipment. Target: under INR 10.

## Decisions

- One repository for backend and frontend.
- Custom agent loop, with no LangChain or LangGraph.
- Claude Haiku on AWS Bedrock, with the model set by configuration.
- MongoDB for storage and Langfuse Cloud for tracing.
- Every endpoint returns `status`, `message`, `errors` and `data`, except the eval hooks, whose format is fixed by the brief.
- Logs mask phones, emails and pincodes by pattern. Free-text addresses have no reliable pattern, so customer text must never be put in a log message.

## Progress

- [x] Repository setup
- [x] Backend scaffold: config, response format, error handlers, masked async logging, MongoDB, health check
- [ ] TMS client
- [ ] NDR intake
- [ ] Conversation agent and eval hooks
- [ ] Write-back and timeline
- [ ] Ops console
- [ ] Safety review
- [ ] Eval harness and deployment
