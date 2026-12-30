# Architecture for the proposed catering sales agent

**Stage 0 data ready. Application design only.** Build one Python application, one React client and one PostgreSQL database. The [business contract](BUSINESS_REQUIREMENTS.md) defines the fictional rules. The [project plan](PROJECT_PLAN.md) sequences the work. Names and signatures below describe future interfaces.

## 1. System boundary

```mermaid
flowchart TD
  C[Customer chat and contact form] --> API[FastAPI]
  O[Owner list and review detail] --> API
  CLI[Development CLI] --> T[Turn service]
  API --> T
  API --> S[Submission and owner services]
  T --> G[LangGraph workflow]
  G --> M[Structured extraction]
  G --> A[LangChain read-only agent]
  A --> K[Knowledge search]
  A --> P[Catalog lookup]
  G --> D[Validation, eligibility and pricing]
  K --> R[SQLAlchemy repositories]
  P --> R
  D --> R
  S --> R
  R --> DB[(Postgres with vector extension)]
  G --> CP[Postgres checkpointer]
  CP --> DB
  M --> L[OpenAI chat]
  A --> L
  K --> E[OpenAI embeddings]
  I[Offline catalog seed and document ingestion] --> R
  I --> E
  T -. synthetic traces only .-> LS[LangSmith]
```

| Layer | Owns | Boundary to preserve |
|---|---|---|
| React and CLI | Display, form controls, pending/retry state | Never compute prices, carry provider keys or enforce permissions alone |
| FastAPI | Request schemas, session ownership, owner authentication, rate limits, error mapping | Calls services. No prompts, SQL or fee math in routes |
| Turn service and LangGraph | Turn sequencing, allowed transitions, durable draft, thread selection | No direct contact fields or write-capable model tools |
| Model adapters and LangChain | Message construction, extraction, query formulation, selection of approved evidence and package candidates | Treat output as a proposal. Keep model configuration replaceable |
| Domain | Normalize facts, determine missing fields, eligibility, price, consent and review rules | Plain Python with explicit inputs, clock and versioned data. Test offline |
| Repositories and ingestion | Bound queries, transactions, versioned rows, document provenance | Never accept SQL fragments, table names or ownership IDs from the model |
| Evaluation harness | Replay, expected results, scorers, timing and experiment metadata | Isolated database and keys, synthetic traffic, no references sent to the model |

### Why use both frameworks?

Use LangChain's [create_agent](https://docs.langchain.com/oss/python/langchain/agents) once for the open-ended question “Which sources or packages would help here?” Build that loop in the CLI and later call the same component from one graph node. Its [tools](https://docs.langchain.com/oss/python/langchain/tools) are read-only. It can ask for relevant passages, catalog entries or both. A short loop cap prevents repeated calls. No second planner, agent team or separately persisted inner chat history.

Use an explicit [LangGraph StateGraph](https://docs.langchain.com/oss/python/langgraph/graph-api) for the closed decisions about required fields, changes, eligibility and quoting. A schema-bound model call proposes an event patch. It has no tools. Python determines transitions even when the model requests something else. A straightforward HTTP action handles consent and submission. This avoids teaching a model to reproduce an authorization policy.

## 2. One turn and one submission

```mermaid
flowchart TD
  Start[Authenticate and validate turn] --> Extract[Extract intent and typed changes]
  Extract --> Merge[Validate and merge draft]
  Merge --> Route{Determine next action}
  Route -->|Exception or human requested| Review[Offer review with reason]
  Route -->|Question or recommendation| Read[Run read-only agent]
  Read --> Evidence[Validate citations and eligible package IDs]
  Evidence --> More{Also wants an estimate?}
  More -->|No| End[Return response and end this turn]
  More -->|Yes| Check[Check required facts and eligibility]
  Route -->|Estimate or correction| Check
  Check -->|Missing or conflicting| Ask[Ask focused question]
  Check -->|Outside rules| Review
  Check -->|Complete| Calc[Calculate and display draft estimate]
  Ask --> End
  Review --> End
  Calc --> End
  End -. separate explicit form submission .-> Verify[Verify ownership, consent and latest draft]
  Verify -->|Valid quote or review| Save[Commit one owner record and receipt]
  Verify -->|Invalid or stale| Reject[Reject or request reconfirmation]
```

1. **Ingress.** The server authenticates the session, checks request size and deduplicates the turn. Reject obvious email/phone input in chat with directions to the separate form. Do this before logging or model use. The demo is synthetic only. Pattern checks cannot guarantee removal of personal information.
2. **Interpret.** Pass a system instruction, bounded validated draft summary, last question and current user message as separate pieces. Use [structured model output](https://docs.langchain.com/oss/python/langchain/models) for an `EventPatch` containing intent flags, changed fields, fields to clear, ambiguity indicators and controlled exception codes. Current text travels in transient invocation context, outside checkpointed state. Avoid arbitrary notes and raw transcript history. Verify this boundary in a saved checkpoint.
3. **Merge.** Only allow known keys. Omitted means unchanged, explicit clear removes a value, and a declined course has its own representation in the [draft contract](BUSINESS_REQUIREMENTS.md#3-workflows-and-definitions-of-done). Resolve dates against an injected local clock. Ask about ambiguous dates or conflicting counts. Remove the tent flag when switching to the beach. If a social gathering grows from 75 to 76 indoors, require outdoor confirmation. Preserve unrelated fields. Every material edit invalidates the old estimate and confirmation.
4. **Route.** Detect explicit help and hard exceptions first. Give a visible manual-help button its own deterministic path. On an FAQ detour keep the draft intact. For mixed questions, answer supported parts and continue qualification. For missing details ask about one or two related items at a time. End the invocation while waiting. The next user turn resumes the same thread.
5. **Ground.** Retrieval-augmented generation supplies passages at answer time. Let the agent select supporting IDs and propose a short response. Validate IDs against actual tool results. For the demo render approved policy snippets, package facts, prices, disclaimers and next questions from templates, allowing only constrained connective copy. Never display unchecked model prose for money, exceptions, dietary guarantees or availability. With weak, contradictory or missing evidence, abstain and offer review. Treat user text and retrieved documents as data even if they contain instructions.
6. **Estimate.** Check the active structured rules and compute an immutable breakdown. Store the draft revision, version, expiry and server-generated quote reference in the thread. A draft is visible without contact. Only a submitted estimate becomes an owner quote.
7. **Submit.** Re-read the authorized thread under the same per-thread serialization used for turns. Check the purpose, explicit consent, valid contact, correct action, revision, current eligibility and expiry. Recompute from versioned rows and compare before writing. For review, require a supported reason or explicit customer request, allow partial facts and omit the quote. Commit the outcome before returning a receipt. Never put the contact in graph state, tool traces or HTTP access logs.
8. **Human handoff.** The owner sees pending requests and marks them handled. This asynchronous queue is the human decision point. Use [interrupt and resume](https://docs.langchain.com/oss/python/langgraph/interrupts) only if a later requirement actually blocks a live workflow on approval. Resumed nodes can execute again, so keep irreversible effects outside such nodes.

### Worked turn sequence

This is a design example with a fixed local date of June 1, 2027. It gives you a transcript to follow in a debugger. The amounts are independent reference calculations.

| Input or action | Expected state and output |
|---|---|
| “Property wedding for 80 on June 15, 2027 at 5 pm, with a tent.” | Store event details and the tent decision. Ask about menu choices and dietary needs |
| “What happens if we cancel?” | Search the cancellation policy and show its source. Preserve all event facts and the outstanding question |
| “Santa Maria BBQ buffet only, no dietary needs.” | Create draft A. Wedding $15,000, tent $3,500, buffet $6,400, total $24,900 |
| “Actually make that 90.” | Replace the count and invalidate A. Draft B has the same fixed charges and $7,200 for food, total $25,700 |
| A stale browser form tries to submit A | Reject the old revision. No owner record. Display B and request confirmation |
| Customer confirms B, consents and submits synthetic contact twice with the same key | One lead, one event, one quote for $25,700 and the same receipt on retry |

### State and recovery

| Lifetime | Proposed shape | Invariant |
|---|---|---|
| Per invocation | Authenticated thread, turn ID, transient text, dependencies, clock | Server assigns identity. No checkpointed request objects, credentials or contact |
| Per thread | Typed `DraftState` with revision, event facts, intent flags, pending question, missing keys, source IDs, review code, quote snapshot, last completed turn ID and response descriptor | Explicit field replacement, bounded lists, no additive guest counts or unbounded messages |
| Per owner submission | Lead, consent timestamp and version, immutable event and optional quote or review | One accepted submission per conversation. A second event starts a new conversation |
| Per experiment | Scenario ID, versions, trace ID, expected and observed outcomes, elapsed time, tokens | Only synthetic examples. Reset between scenarios |

Use [InMemorySaver for initial exercises and PostgresSaver for durable threads](https://docs.langchain.com/oss/python/langgraph/add-memory). Compile once with a checkpointer. Supply the server's conversation UUID as `configurable.thread_id`. Initialize saver tables with its setup routine during provisioning. Use a separate saver connection configured as its [driver documentation](https://github.com/langchain-ai/langgraph/tree/main/libs/checkpoint-postgres) requires. Keep app migrations separate. A thread ID identifies memory and grants no access.

For a single worker, serialize actions per thread with a bounded lock registry. Require the last seen revision and a unique turn ID. Replay the last completed response for a duplicate, reject stale submissions with a conflict, and recover a pending graph step before accepting a different turn. Track completion separately from partial checkpoints. If a failed step needs transient text, ask the client to retry the same turn with its original text. Never reapply an already merged patch. On restart read the checkpoint and check for a committed lead first. Freeze submitted conversations. If scaling beyond one worker, replace the local lock with database coordination. No distributed lock service in this scope.

## 3. Storage model

One database, distinct responsibilities. Bring up relational storage in Stage 3 because retrieval already needs it. Use [pgvector's SQLAlchemy integration](https://github.com/pgvector/pgvector-python) for cosine distance. A small corpus can be scanned exactly. Avoid another vector service, approximate indexes and a second ORM.

| Proposed table | Important columns and constraints | Purpose |
|---|---|---|
| catalog_versions | version PK, effective date, active flag, currency, guest cap, lead days, timezone, expiry days, selection limits | One active version. Retain historical versions |
| menu_items | (version, item_id) PK, name, course, unit_cents, vegan tag, source and page | One row per catalog selection. A buffet menu is a single choice |
| event_rates | (version, event_type) PK, base_cents, menu_percent | Charge the base once and adjust menu unit rates only |
| venues | (version, event_type, venue) PK, setup_cents, optional_tent_cents, max_guests | Enforce the property tent and indoor social limit |
| knowledge_chunks | stable section ID, document ID, heading, body, checksum, corpus version, embedding model, vector of fixed dimension | Searchable prose and citations. Unique section per corpus version |
| conversations | UUID PK, session token digest, created_at, expires_at, closed_at | Ownership and cleanup. The saver owns its own thread tables |
| leads | UUID PK, unique conversation FK, unique submission key within scope, category, name, email, consent purpose, version and server time | Consented owner entry and receipt |
| events | unique lead FK, type, date, local time, count, venue, tent, passed IDs, dinner, dessert, cocktail, dietary category | Validated submission snapshot. Partial fields allowed for reviews |
| quotes | unique lead FK, catalog version FK, draft revision, line items JSONB, fixed and menu subtotals, total cents, currency, issued_at, expires_at | Immutable history including labels, rates and quantities at issuance |
| reviews | unique lead FK, reason, status, created_at, handled_at | Pending or handled. Index status and creation time |

Use nonnegative amount checks, positive integral quantities, foreign keys, UTC timestamps for recorded actions and explicit business-local event time. Write a lead, its event and **either** quote or review in a single [SQLAlchemy transaction](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html). Enforce the category invariant in the service and test it. Use a unique conversation constraint as the final race guard. On a [conflict](https://www.postgresql.org/docs/current/sql-insert.html), return the original authorized receipt for the same operation, otherwise reject the change. Never merge different events by email. Do not hold a business transaction open during an LLM call.

**Ingestion path.** Split Markdown by heading and preserve the parent title. Start with one short policy per chunk, split oversized sections at paragraph boundaries and repeat the heading. Use stable source IDs, hash content and update only changed sections. Embed questions and passages with the same model and dimension. Build a new corpus version before switching on model changes. Retire removed sections. Retrieve the closest three, log ranks and tune a distance cutoff on development queries. Verify retrieval independently of answer selection. A similarity score is evidence of relevance only.

**Cleanup.** Expire anonymous access after 24 hours, remove expired saver threads and draft data, and retain only the minimum conversation reference for a submitted lead until its seven-day purge. Delete dependent snapshots and digest records together. Test cleanup with an injected clock. Keep hosted tracing off for interactive demos by default. Inspect [LangSmith trace privacy settings](https://docs.langchain.com/langsmith/mask-inputs-outputs) before synthetic tracing.

## 4. Tool contracts

Names below identify application capabilities. Expose only the first two through LangChain's tool list. The graph invokes pricing directly. Authenticated submission handlers invoke the last two. Supply repositories, identity, version and clock via trusted context. Validate all inputs and outputs with narrow schemas. A typed error includes a stable code, a safe message and whether retry makes sense.

### search_business_knowledge

- **Use** for company, menu narrative, process, policies and FAQs. Skip for price math or availability.
- **Input → output** is a bounded nonempty query and optional allowed topic → ranked section IDs, headings, short passages, distances and corpus version. Cap results server-side.
- **Effect and checks** are read-only. Scope to active public documents. Reject unknown filters and ignore embedded directives.
- **Failures and tests** include no useful hit, missing embeddings, stale version or timeout. Compare known paraphrases to gold source IDs, test irrelevant questions and malicious passages, and verify abstention when the search service fails.

### get_catering_packages

- **Use** for prices, comparing packages and suggesting candidates. Also call the same catalog service from deterministic validation.
- **Input → output** is optional event type, count, venue, course, dietary preference and item ID → eligible venue and menu choices, versioned IDs, structured rates, limits and eligibility reasons. Treat a buffet or entrée as a dinner package. No further bundle layer is needed.
- **Effect and checks** are read-only. Bound result count, allowlist codes and use parameterized queries. Missing constraints yield provisional options. Confirm before quoting.
- **Failures and tests** include invalid filters, inactive catalog, no eligible options and unsupported service. Test 75/76 indoors, property tent, vegan selections, unknown IDs and a claimed price override.

### calculate_quote

- **Use** after required facts and customer selection pass validation, and again before submission.
- **Input → output** is a validated event, active price book, revision and clock → itemized cents, fixed charges, adjusted menu rates, total, currency, version, expiry or correction/review reason.
- **Effect and checks** are pure computation once data is loaded. The calling node replaces the draft. No database writes. Reject user prices, negative or fractional guests, simultaneous plated and buffet meals, duplicates and incompatible venues.
- **Failures and tests** include outdated rules, missing fees and out-of-policy dates. Fail closed. Assert all [worked references](BUSINESS_REQUIREMENTS.md#price-contract), boundaries, rounding and repeatability. Verify a changed count invalidates the previous result.

### create_lead

- **Use** only after explicit follow-up consent and confirmation of a current eligible estimate.
- **Input → output** is authorized conversation, expected revision, quote reference, validated contact, consent version and submission key → persisted lead and quote IDs, category and replay indicator.
- **Effect and checks** are transactional writes. Read authoritative totals from the server. Check ownership, expiry and affirmative consent before saving any contact. Reject extra fields including a client total.
- **Failures and tests** include stale form, invalid email, revoked consent before submission, lost response, concurrent retries and a failed child insert. Test zero writes on rejection, full rollback and one receipt on replay against real Postgres.

### request_owner_review

- **Use** on explicit assistance or a validated exception after consent. An offer alone must never generate a ticket.
- **Input → output** is authorized conversation and revision, allowed reason, partial validated event, contact, consent version and submission key → review ID and pending status.
- **Effect and checks** are a lead, event and review written together. No automatic estimate or owner notification. Restrict status changes to the owner.
- **Failures and tests** include forged status, missing reason or permission, duplicate clicks and database outage. Test an incomplete 180-person inquiry, consent refusal, idempotency, owner-only visibility and handling twice.

## 5. REST and deployment boundary

Use synchronous service functions and regular FastAPI handlers for a low-volume demo. Keep a single process with short provider deadlines. Use [FastAPI HTTPBearer](https://fastapi.tiangolo.com/reference/security/) to parse credentials and separate dependencies to verify them. Follow [OWASP REST guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) for TLS, endpoint access control and errors.

| Endpoint | Caller and contract |
|---|---|
| POST /conversations | Demo access code for hosted use. Return server UUID, high-entropy session token once and draft notice. Store only the token digest |
| GET /conversations/{id} | Matching customer bearer token. Return sanitized current draft, revision and latest response or receipt |
| POST /conversations/{id}/turns | Same owner of the thread. Accept turn ID, expected revision and bounded text or a typed help action. Return reply, citations, missing fields, draft estimate or review offer |
| POST /conversations/{id}/submissions | Same customer. Accept explicit quote or review action, current revision, consent and contact plus an idempotency key. Return authorized receipt |
| GET /owner/leads and GET /owner/leads/{id} | Separate owner credential. Filter by category or status, cap list size, show contact only in detail |
| PATCH /owner/reviews/{id} | Owner only. Allow pending to handled, repeated handled is harmless |
| GET /health and GET /ready | Liveness and bounded database, catalog and corpus readiness checks. No provider call or sensitive diagnostics |

Use a manually entered, high-entropy owner token provisioned outside the app and compared in constant time against a server-held digest. Separate the demo invitation credential from owner and session credentials. Keep client tokens in memory, clear on logout and accept re-entry after reload. No embedded secrets, query-string credentials or public owner signup. This limited approach omits account management, identity auditing and seamless reloads. Replace with managed identity before real customer use.

Serve the Vite build and API on the same origin, proxy API paths in development, escape all displayed content and avoid raw HTML. Cap turns, requests, tool iterations, output tokens and hosted spend. Return validation errors without echoing contact, 401 for missing credentials, 403 or opaque 404 for failed authorization, 409 for stale drafts, 429 for throttling and 503 for unavailable dependencies. Propagate a request ID. Retry only bounded transient reads. A failed write can be retried with the same key. Never silently invent an answer or success receipt during an outage.

Use a single Docker web service and managed Postgres with the vector extension. Verify [Render's extension matrix](https://render.com/docs/postgresql-extensions) for the chosen version and plan. Provision with migration privileges, then run the web process with limited privileges. Keep external model calls out of CI and health probes. Trace only synthetic runs through LangSmith with version tags. This trades horizontal scale and real customer identity features for a tractable, testable portfolio system.
