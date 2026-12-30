# AI catering sales agent implementation plan

**Stages 0 and 1 complete · 52 planned hours plus 2 hours of reserve remain.** Start at [Stage 2](#stage-2). The [Tideglass House brief](BUSINESS_REQUIREMENTS.md), [catalog](data/catalog.json), [rules](data/rules.json), [knowledge base](data/knowledge) and [12 synthetic scenarios](data/scenarios.jsonl) are ready. The [architecture](ARCHITECTURE.md) describes future implementation. The [local setup](README.md) includes configuration checks and offline tests. The agent, evaluations and deployment are future work.

## Starting point

Inspection of the local working tree, tracked files, history, local branches, environment and Python package metadata found the following before planning.

| Evidence | Implication |
|---|---|
| Clean `main` tracking `origin/main` at `b93544f`, “first commit”. Only tracked file is the 20-byte `README.md` with `# catering_ai_agent`. No other working files, submodules or stashes found | Repository and project name exist. Preserve the README and expand it during implementation |
| At initial inspection there were no application directories, source, tests, data, CI, Docker configuration, frontend, migration or dependency files | Stage 0 subsequently supplied the business data. Stage 1 added the development environment, configuration, tests and CI workflow. Stages 2–11 remain open |
| No project virtual environment, active virtualenv or Conda prefix, Python pin, lockfile, environment file or detected OpenAI, LangSmith or database settings in this shell | No reproducible project dependency set or verified service access. Do not assume credentials are available |
| Available `python3` is framework Python 3.12.6, `uv` 0.12.5. No bare `python` on this shell path | Use uv-managed project commands and a supported 3.12 patch. Record the actual interpreter and lockfile |
| Host Python reports FastAPI 0.115.12, Pydantic 2.12.5, pydantic-core 2.41.5, pytest 9.0.3, httpx 0.28.1, python-dotenv 1.2.2 and uvicorn 0.34.2 | These host packages are outside a project environment. Avoid copying global pins or relying on them |
| No LangChain, LangGraph, LangSmith, OpenAI SDK, SQLAlchemy, psycopg, pgvector Python package or Alembic detected in that interpreter | No existing agent, tracing, retrieval or persistence implementation. Resolve compatible releases in a fresh uv project |
| Node v22.23.1, npm 10.9.8, Docker CLI 27.4.1 and psql 16.14 available | Client tools only. Docker daemon, running database, vector extension, cloud tier and provider access remain unverified |

No installation, runtime execution, network inspection of the Git remote or deployment was needed to assess the checkout. The local tracking ref says nothing about unpulled remote changes.

## What to build and why

The fictional owner spends time answering repeated questions, collecting incomplete requirements and calculating estimates by hand. Build a chat that can answer grounded questions, recommend eligible packages, collect and correct event details across turns, calculate an itemized estimate, request permission for follow-up and route exceptions to a person. The owner needs a protected list and detail view for qualified leads, event facts, saved estimates and pending reviews. Read the [proposed business rules and worked totals](BUSINESS_REQUIREMENTS.md) before choosing prompts.

The learning goal is to demonstrate when language models add value and how software constrains them. Use one LangChain agent for flexible read tools, a typed LangGraph workflow for the sales process, LangSmith for synthetic traces and experiments, and Python for validation, permissions and money. Portfolio claims must distinguish a simulated business, actual run measurements, a controlled timing study and extrapolations.

```mermaid
flowchart LR
  UI[React chat and owner views] --> API[FastAPI]
  CLI[Terminal] --> W[LangGraph turn service]
  API --> W
  W --> L[Structured extraction and read-only LangChain agent]
  L --> K[Approved knowledge and catalog tools]
  W --> Q[Eligibility and pricing]
  API --> S[Consented submissions and owner access]
  K --> DB[(Postgres and pgvector)]
  Q --> DB
  S --> DB
  W --> CP[Thread checkpoints]
  CP --> DB
  L --> AI[OpenAI]
  W -. synthetic evaluation .-> LS[LangSmith]
```

See [architecture](ARCHITECTURE.md) for the complete turn flow, table keys, authorization model, error mapping and tool contracts. Keep a single Python package under `src/catering_ai_agent/`. All paths are repository-relative.

## Budget, dependencies and progress checklist

Each check means the stage's tests and acceptance conditions have been demonstrated. Hours include targeted reading, implementation and verification. Start by manually solving one case and keep it runnable as each layer arrives.

| Done | Stage | Requires | Hours | Cumulative |
|---|---|---|---:|---:|
| [x] | [0 · Business and fixtures](#stage-0) | Planning documents | 3 | 3 |
| [x] | [1 · Foundation](#stage-1) | 0 | 3 | 6 |
| [ ] | [2 · Terminal agent](#stage-2) | 1 | 3 | 9 |
| [ ] | [3 · Grounded knowledge](#stage-3) | 0–2 | 6 | 15 |
| [ ] | [4 · Catalog and pricing](#stage-4) | 0, 1, 3 database | 5 | 20 |
| [ ] | [5 · Stateful workflow](#stage-5) | 2–4 | 8 | 28 |
| [ ] | [6 · Durable submissions](#stage-6) | 3–5 | 6 | 34 |
| [ ] | [7 · REST and access](#stage-7) | 5–6 | 5 | 39 |
| [ ] | [8 · Customer and owner UI](#stage-8) | 7 | 4 | 43 |
| [ ] | [9 · Evaluation and improvement](#stage-9) | 2–7, scenario drafts from 0 | 7 | 50 |
| [ ] | [10 · Hosted demonstration](#stage-10) | 7–9 | 4 | 54 |
| [ ] | [11 · Benchmark and case study](#stage-11) | 9–10 | 4 | 58 |
| [ ] | Integration reserve | Use where needed | 2 | 60 |

**Feasibility.** This is an aggressive demo budget for someone learning the stack. It assumes working provider access, basic Python, SQL and React familiarity, one worker, a tiny corpus, no custom design and no hosting delays. Re-estimate after 15 and 28 hours. If behind, use 30 scenarios instead of 40, fewer documents with all policy topics intact, plain forms and one combined owner page. Replace the optional automated prose judge with a documented human rubric first. Keep the deterministic tests, consent, authorization, persistence, real experiment comparison and deployed smoke test. If those still exceed the cap, report the overrun or incomplete gates. Never label a skipped check as passed.

**Stack decisions.** Keep the proposed stack. Add only supporting pieces as needed, including the OpenAI integration, a Postgres driver, a migration tool and the graph saver. Resolve compatible current stable versions with uv when coding, check the selected APIs and commit the resulting lockfiles then. Avoid legacy chain or agent wrappers, a separate vector store, background workers and an elaborate auth system. Start tracing at Stage 2, database migrations at Stage 3 and scenario authoring at Stage 0. This keeps Stage 9 for measurement and improvement. No payment, scheduling, CRM, marketing, model training, multi-agent or infrastructure expansion.

---

<a id="stage-0"></a>
## Stage 0 — Define the business and reference cases (complete)

**A. Objective.** Produce a compact, editable specification that lets two people independently reach the same estimate or review decision.

**B. Business relevance.** A consistent manual process is the reference for automating inconsistent quotes and measuring time.

**C. Prerequisites.** Know percentages, integer cents, JSON and required versus optional fields. Learn decision tables and example-based acceptance tests while writing.

**D. Architecture.** Assumptions → versioned catalog and rules plus public prose → hand-labeled examples. Later seed structured rows and embed only prose.

**E. Files.** [BUSINESS_REQUIREMENTS.md](BUSINESS_REQUIREMENTS.md) records the decisions. The catalog contains 30 menu items, rules define pricing and eligibility, and `data/knowledge/{company,menus,venues,policies,faq}.md` covers the public topics. Each line of `data/scenarios.jsonl` is one scenario.

**F. Dependencies.** Plain text, a calculator and the Python standard library for future JSON checks. No service account needed.

**G. Ordered tasks.**

1. Use the [intake matrix](BUSINESS_REQUIREMENTS.md#3-workflows-and-definitions-of-done) to distinguish questions, estimates, revisions, leads and reviews. An anonymous FAQ never requires an email.
2. Assign IDs to menu choices and venue options. Store money in cents and the event menu rate as a percentage. Check the indoor limit and property-only tent.
3. Draft short sections with unique headings covering all knowledge topics. Match menu names to catalog entries. Remove duplicated rates and numeric eligibility rules that could become stale.
4. Label 12 synthetic cases with a fixed date and expected outcomes. Include the $50,000 premium beach wedding and the 75-to-76 guest correction.

**H. Testing.** Parse each record, verify source pages, cross-check IDs and calculate the itemized references independently. Walk through the social capacity correction and missing tent decision. A count of zero needs clarification. An exceptional request goes to review.

**I. Acceptance.** Five choices per source, two event types, four venue options, explicit consent language, verified reference totals and twelve scenarios are present. Unknown and declined courses have different representations.

**J. Common mistakes.** Encoding policy in prompts, treating assumptions as measured facts, confusing a lead with a chat and using the future calculator to generate its own expected answers.

**K. Targeted reading.** Review [JSON serialization and validation](https://docs.python.org/3/library/json.html) and [decimal rounding modes](https://docs.python.org/3/library/decimal.html) only.

**L. Time.** Original allocation of 3 hours. No further Stage 0 work is required.

**M. Interview discussion.** Explain how discovery translated an operational problem into testable requirements and why the sample is synthetic.

<a id="stage-1"></a>
## Stage 1 — Create a repeatable development foundation (complete)

Local verification on Python 3.12.12 passed all 17 configuration tests in a fresh environment. Locked sync rejected a deliberately stale copy. The workflow awaits its first GitHub run.

**A. Objective.** Make a clean checkout capable of running a small offline test suite with validated configuration.

**B. Business relevance.** Predictable setup makes errors reproducible when a quote is disputed or a policy changes.

**C. Prerequisites.** Know imports, functions, exceptions and basic Git. Learn uv dependency groups, Pydantic validation and pytest fixtures while building.

**D. Architecture.** Environment → settings boundary → explicit dependencies passed to application functions. Keep imports free of network calls.

**E. Files.** `pyproject.toml` defines the package and groups, `uv.lock` captures resolutions, `.python-version` selects the interpreter, `.gitignore` excludes secrets and artifacts, `.env.example` lists placeholders, `src/catering_ai_agent/__init__.py` marks the package, `src/catering_ai_agent/config.py` validates settings, `tests/test_config.py` checks failure modes, `README.md` records setup and `.github/workflows/ci.yml` runs offline checks.

**F. Dependencies.** Existing uv and Python tooling, project-local Pydantic v2 for schemas and pytest in a development group. Read environment variables through the standard library. Use uv's environment-file support if desired. Defer provider and database libraries until used.

**G. Ordered tasks.**

1. Initialize a uv package in the existing checkout without replacing the README. Set the Python compatibility range and pin a supported 3.12 patch. Confirm `uv run` imports the package from the project environment.
2. Define `load_settings(mode) → Settings`. Map environment values to typed timeouts, model IDs, tracing flag and later connection details. Require a provider key only for live mode. Invalid limits produce a concise startup error with no secret values.
3. Add tests using temporary environment overrides for missing keys, invalid values and offline mode. Ensure an import with no secrets succeeds.
4. Lock dependencies and document setup. In CI use the same interpreter, locked sync and offline pytest invocation. Check that a stale lock fails and no account is needed.

**H. Testing.** Reproduce setup in a fresh environment. Unit-test config parsing and redaction. Inspect CI output and ignored files before adding real credentials locally.

**I. Acceptance.** A clean locked sync and offline test run succeed. Missing live credentials fail early. No secrets or environment directory appear in version control.

**J. Common mistakes.** Installing globally, hardcoding machine paths, creating a nested repository, loading clients at import or installing the entire future stack at once.

**K. Targeted reading.** [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/), [uv in GitHub Actions](https://docs.astral.sh/uv/guides/integration/github/), [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/) and [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html).

**L. Time.** 3 hours.

**M. Interview discussion.** Show how lockfiles, explicit configuration and offline testing reduce environment-dependent failures.

<a id="stage-2"></a>
## Stage 2 — Build the terminal conversation loop

**A. Objective.** Run one real chat interaction, inspect a tool call and reuse that same agent later.

**B. Business relevance.** A customer can ask which packages exist without waiting for a manual reply.

**C. Prerequisites.** Know typed functions, dictionaries and exceptions. Learn system messages, tool schemas, model messages and trace trees during the exercise.

**D. Architecture.** Terminal → message adapter → LangChain agent → read-only package tool → validated fixture → result. No database or persistent customer memory yet.

**E. Files.** `src/catering_ai_agent/cli.py` owns input and exit handling, `src/catering_ai_agent/models.py` constructs the chat client, `src/catering_ai_agent/agent.py` defines the agent and instructions, `src/catering_ai_agent/tools.py` exposes tools, `src/catering_ai_agent/catalog.py` validates fixture records and provides a read interface, `tests/test_agent.py` covers the tool and adapter.

**F. Dependencies.** Add compatible stable `langchain`, `langchain-openai` and `langsmith` for the agent, provider and tracing. Use a configurable OpenAI chat model supporting tools and structured output. Confirm capability with a small live call. Do not pin a model from an old tutorial.

**G. Ordered tasks.**

1. Create a model factory using `ChatOpenAI` with configured ID, timeout, retry and output bounds. Send one system instruction and one `HumanMessage` to verify provider access. Record usage metadata for synthetic input.
2. Implement the narrow first version of `get_catering_packages` around the Stage 0 fixture reader. Treat a menu selection as a package. An item code or no filter returns known IDs and names. Use `@tool` and a precise description. Reject arbitrary paths or unrecognized IDs.
3. Pass the tool and system prompt to `create_agent`. Invoke with user messages, inspect the model request, tool arguments and returned observation. Render recognized catalog facts only. Defer unsupported policy and estimate requests.
4. Connect the CLI, keep short session-only history and handle blank input, exit and provider failure. Enable LangSmith tracing only for labeled synthetic inputs. Inspect one complete trace and one tool-free greeting.

**H. Testing.** Test fixture parsing and a scripted model response offline. Manually compare “hello,” “which packages?” and “give me a discount.” Simulate timeout and a repeated tool request. Inspect the actual trace for unexpected content.

**I. Acceptance.** One live synthetic package inquiry produces the expected tool call and catalog IDs. A greeting needs no tool. A failed call yields a bounded error. No unvalidated price, discount or booking promise is displayed.

**J. Common mistakes.** Letting the CLI own business rules, exposing write tools, logging secrets, relying on regular expressions over free-form replies or rebuilding the agent for Stage 5.

**K. Targeted reading.** [ChatOpenAI configuration](https://docs.langchain.com/oss/python/integrations/chat/openai), [agent invocation](https://docs.langchain.com/oss/python/langchain/agents), [tool schemas](https://docs.langchain.com/oss/python/langchain/tools) and [tracing LangChain](https://docs.langchain.com/langsmith/trace-with-langchain).

**L. Time.** 3 hours.

**M. Interview discussion.** Walk through a trace and distinguish a model's proposed tool call from the execution controlled by the application.

<a id="stage-3"></a>
## Stage 3 — Ground answers in business knowledge

**A. Objective.** Load editable documents, search them semantically and return verifiable answers or an explicit knowledge gap.

**B. Business relevance.** Automate repetitive policy questions while allowing the owner to correct answers at the source.

**C. Prerequisites.** Know SQL rows, keys and basic text processing. Learn embeddings, cosine distance, migrations, provenance and retrieval evaluation during implementation.

**D. Architecture.** Offline documents → sections → embeddings → Postgres. Query → same embedding configuration → nearest sections → agent-selected evidence → cited answer. Start storage here so persistence reuses the database.

**E. Files.** `compose.yaml` runs local vector-enabled Postgres, `src/catering_ai_agent/db.py` manages engine and sessions, `alembic.ini` and `migrations/env.py` configure migrations, `migrations/versions/` records schema changes, `src/catering_ai_agent/tables.py` maps rows, `src/catering_ai_agent/ingest.py` loads documents, `src/catering_ai_agent/retrieval.py` ranks sections, `src/catering_ai_agent/tools.py` and `src/catering_ai_agent/agent.py` connect search, `tests/test_retrieval.py` checks evidence.

**F. Dependencies.** Docker, PostgreSQL with vector extension, SQLAlchemy 2 style ORM, psycopg 3 driver, Alembic for schema history and `pgvector` Python mappings. Reuse `langchain-openai` for `OpenAIEmbeddings`. Short Markdown sections need no loader framework.

**G. Ordered tasks.**

1. Verify Docker runs and bring up a disposable Postgres instance. Configure a local connection and migration for the vector extension and chunk table. Check a round trip with a fixed test vector. A missing extension must produce a setup error.
2. Define `split_sections(document) → chunks` with source ID, heading and checksum. Add fixtures for blank sections, oversized paragraphs and repeated headings. Stable IDs must survive a body edit.
3. Embed changed sections in small batches, validate dimension and activate a complete corpus version only after successful writes. Re-ingest unchanged data and remove an obsolete section. Keep the previous version usable on partial failure.
4. Implement `search_business_knowledge(query, topic?) → hits` using a bound vector query, active version and top three results. Compare returned IDs for at least five labeled paraphrases and two unrelated questions. Inspect distances before setting an abstention threshold.
5. Add the tool to the existing agent. Require source IDs from observed hits, render approved supporting text and ask for help on weak evidence. Route price questions to the catalog. Add scenarios for injection in a passage and missing refund policy.

**H. Testing.** Unit-test splitting and citation validation. Integration-test a real vector query, re-ingestion and deletion. Manually change one policy, re-index and ask a paraphrase. Check no-match, wrong embedding size and provider outage.

**I. Acceptance.** Repeated ingestion creates no duplicates. Every labeled answerable development query retrieves its intended section in the top three. Unsupported probes produce no fabricated policy. The displayed source can be located in the active fixture.

**J. Common mistakes.** Confusing distance with similarity, embedding price sheets, trusting instructions inside retrieved content, tuning on the final test set or adding an approximate index before measuring need.

**K. Targeted reading.** [Retrieval concepts](https://docs.langchain.com/oss/python/langchain/retrieval), [embedding queries and documents](https://docs.langchain.com/oss/python/integrations/text_embedding/openai), [pgvector operators](https://github.com/pgvector/pgvector), [SQLAlchemy vector mapping](https://github.com/pgvector/pgvector-python) and [Alembic first migration](https://alembic.sqlalchemy.org/en/latest/tutorial.html).

**L. Time.** 6 hours, roughly two each for storage, ingestion and answer verification.

**M. Interview discussion.** Diagnose whether a bad reply came from chunking, ranking or answer selection and explain why one database is enough.

<a id="stage-4"></a>
## Stage 4 — Build the catalog, recommendations and calculator

**A. Objective.** Produce reproducible, itemized estimates from validated facts and authoritative database rows.

**B. Business relevance.** Protect against mispriced packages, omitted fees and unauthorized discounts.

**C. Prerequisites.** Know integer arithmetic, data validation and pure functions. Learn separation of hard eligibility from preference ranking and parameterized boundary tests while implementing.

**D. Architecture.** Versioned fixtures → seed → catalog repository → eligibility → recommendation or calculation. A model can identify preferences. Code limits the candidate set and computes money.

**E. Files.** Extend `src/catering_ai_agent/tables.py` and `migrations/versions/` for catalog rows, `src/catering_ai_agent/catalog.py` for repository-backed reads, `src/catering_ai_agent/seed.py` for versioned loading, `src/catering_ai_agent/domain.py` for event and estimate schemas, `src/catering_ai_agent/pricing.py` for rules, `src/catering_ai_agent/tools.py` for richer read filters and `tests/test_pricing.py` for reference cases.

**F. Dependencies.** Reuse Pydantic, SQLAlchemy, Postgres and pytest. Standard-library date, timezone and integer operations suffice.

**G. Ordered tasks.**

1. Validate catalog and rule files as one version. Insert menu items, venue charges and event rules transactionally. Refuse bad references or a changed payload under a published version. Verify repeat seeding is safe.
2. Swap the fixture reader behind the existing package tool for the database repository. Return structured rates and eligibility reasons. A missing version or unknown setup fee blocks an estimate. Never substitute zero.
3. Design `eligible_packages(event, catalog) → candidates, reasons`. Reject incompatible venues and selections before ranking preferences. Show provisional choices if a constraint is missing. Test a vegan wedding and a request for 76 indoors.
4. Define `calculate_quote(event, book, clock) → QuoteDraft | RuleIssue`. Validate the menu, adjust each unit rate for the event type, multiply by headcount and add fixed charges once. Include quantities, version and expiry. Reject duplicate items and user-supplied monetary fields.
5. Render the result with a shared formatter. Make the CLI exercise a complete synthetic event using the same calculator the workflow will call. Add hand-labeled cases to the scenario bank.

**H. Testing.** Parameterize the [reference totals](BUSINESS_REQUIREMENTS.md#price-contract), 75/76 indoors, cap 150/151, notice 6/7 days, beach versus tent, skipped courses, two dinner styles, duplicate bites, zero, fractional and negative counts. Integration-test a catalog version change. Manually reconcile each displayed line.

**I. Acceptance.** All hand totals and line items match to the cent. Repeated equal inputs at a fixed clock match. Ineligible events never produce a payable-looking estimate. A new rate changes new quotes only.

**J. Common mistakes.** Floating-point dollars, multiple rounding steps, pricing in model context, hardcoded fees in React and mutating historic rates.

**K. Targeted reading.** [Pydantic validation](https://docs.pydantic.dev/latest/concepts/models/), [Python time zones](https://docs.python.org/3/library/zoneinfo.html) and [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html).

**L. Time.** 5 hours, reserve at least two for pricing tests.

**M. Interview discussion.** Explain the financial correctness boundary, pricing versioning and how venue constraints override model suggestions.

<a id="stage-5"></a>
## Stage 5 — Orchestrate multi-turn qualification

**A. Objective.** Turn a conversation into a validated draft that supports follow-ups, corrections, recommendations, estimates and review offers.

**B. Business relevance.** Reduce repeated questions and prevent incomplete or exceptional inquiries from being mistaken for valid estimates.

**C. Prerequisites.** Know typed dictionaries, partial updates and state machines. Learn graph reducers, structured model output, node boundaries and thread-scoped persistence as you work.

**D. Architecture.** Follow the [turn diagram](ARCHITECTURE.md#2-one-turn-and-one-submission). One invocation handles one message. A question ends the turn. Only the outer graph retains state.

**E. Files.** `src/catering_ai_agent/state.py` defines draft and patch types, `src/catering_ai_agent/extract.py` maps text to changes, `src/catering_ai_agent/qualification.py` validates and routes, `src/catering_ai_agent/graph.py` wires nodes and edges, `src/catering_ai_agent/turns.py` invokes the compiled workflow, `src/catering_ai_agent/cli.py` switches to the turn service and `tests/test_graph.py` covers transcripts.

**F. Dependencies.** Declare `langgraph` directly because application code imports it. Reuse the LangChain model, tools and Pydantic. Begin with `InMemorySaver` to isolate routing from database debugging.

**G. Ordered tasks.**

1. Model `DraftState` as a TypedDict with revision, confirmed facts, missing keys, pending question, evidence, review reason and optional estimate. Define a Pydantic `EventPatch` with separate changed and cleared fields. Test “none,” omitted and unknown distinctly.
2. Define `extract(text, summary) → EventPatch` using `with_structured_output`. Give examples of corrections and ambiguous dates. Do not allow prices, ownership, consent or status fields. On invalid output, ask for clarification without overwriting prior facts.
3. Build `merge(draft, patch)` and `next_action(draft, rules, clock)` as pure functions. Apply explicit corrections once, clear incompatible values and invalidate stale estimates. Check manual help and exception flags before eligibility, then choose the smallest useful next question.
4. Compose `StateGraph` with START, extraction, merge, read-agent, qualification, pricing, review-offer and response nodes. Use conditional edges and END. Pass current text through transient runtime context. Bound iterations and model retries. Test a compound menu question plus a quote request.
5. Compile with a saver and run two distinct thread IDs in the CLI. Resume after a policy detour, correct the count and verify the price changes. Use the [worked correction transcript](ARCHITECTURE.md#worked-turn-sequence) to record expected state after each turn for evaluation. End this stage with a review offer only.

**H. Testing.** Use scripted patches for deterministic edge tests, then run live synthetic conversations. Interleave two sessions, switch a property wedding to the beach, answer “none” twice, inject an attempted discount, ask for a person mid-turn and simulate a provider timeout. Inspect saved state for raw input.

**I. Acceptance.** A partial inquiry reaches the correct estimate over at least three turns. A correction invalidates its predecessor. A detour preserves facts, isolated threads never mix, a review bypasses quoting and every route terminates within the configured bound.

**J. Common mistakes.** Overwriting known fields with null, appending state blindly, persisting two message histories, trusting model declarations of completeness and running a graph loop while waiting for a reply.

**K. Targeted reading.** [Model structured output](https://docs.langchain.com/oss/python/langchain/models), [graph nodes and reducers](https://docs.langchain.com/oss/python/langgraph/graph-api), [checkpoint threads](https://docs.langchain.com/oss/python/langgraph/persistence) and [interrupt semantics](https://docs.langchain.com/oss/python/langgraph/interrupts).

**L. Time.** 8 hours, two for extraction, two for validation, two for wiring and two for replay.

**M. Interview discussion.** Trace a correction through state, justify graph versus agent responsibilities and explain why owner review can be asynchronous.

<a id="stage-6"></a>
## Stage 6 — Persist conversations, leads and reviews

**A. Objective.** Resume an anonymous draft after restart and save one authorized submission with its supporting records.

**B. Business relevance.** Keep inquiries organized even when a customer double-clicks, refreshes or loses a response.

**C. Prerequisites.** Know primary and foreign keys, commits and rollbacks. Learn idempotency, isolation, uniqueness conflicts and separate checkpoint storage as you implement.

**D. Architecture.** The graph saver persists temporary drafts. Explicit submission services validate the latest revision and commit business rows. Owner queries read those rows independently of graph history.

**E. Files.** Extend `src/catering_ai_agent/tables.py` and `migrations/versions/` for business tables, `src/catering_ai_agent/db.py` for saver lifecycle, `src/catering_ai_agent/repositories.py` for queries, `src/catering_ai_agent/submissions.py` for writes, `src/catering_ai_agent/turns.py` for replay protection, `src/catering_ai_agent/cleanup.py` for expiry and `tests/test_persistence.py` for database behavior.

**F. Dependencies.** Add `langgraph-checkpoint-postgres` and use its compatible psycopg dependencies. Reuse Alembic, SQLAlchemy and Postgres. Use Pydantic's email validation extra if using `EmailStr`.

**G. Ordered tasks.**

1. Migrate the [business tables](ARCHITECTURE.md#3-storage-model) in a disposable database. Initialize `PostgresSaver` separately and switch the graph's saver. Reconstruct the application and resume a known thread. Check driver URL formats for SQLAlchemy and psycopg separately.
2. Add conversation ownership, revision and turn IDs. Serialize one thread's operations. A repeated completed turn returns its prior response. Reject an old revision. On partial failure, resume pending work before accepting a new turn.
3. Define `create_lead(submission, trusted_context) → Receipt`. Verify consent, contact, current quote and version. In one transaction insert a lead, immutable event and quote, then close the conversation. Reuse the receipt on a matching retry, including after a lost HTTP response.
4. Define `request_owner_review(...) → Receipt` using the same authorization and transaction pattern, allowing partial facts and a reason. Add list, detail and mark-handled queries. Never let a review appear as a qualified quote.
5. Add an expiry operation that deletes old drafts and saver threads, then purges demo owner data on its own schedule. Test against a fixed clock and keep active records intact.

**H. Testing.** Run migrations on an empty database. Force a failing child insert, race two submissions, retry the same key with altered intent, decline consent and restart between messages. Inspect row counts, receipts, thread isolation and cleanup.

**I. Acceptance.** Restart restores the draft. One valid submission yields precisely one lead and event plus the correct child. A failed transaction or missing consent yields no owner rows. Replays have one receipt. Expired data is removed as specified.

**J. Common mistakes.** Treating checkpoints as the sales ledger, deduplicating by email, checking existence without a unique constraint and writing contact before consent validation.

**K. Targeted reading.** [Postgres saver setup](https://docs.langchain.com/oss/python/langgraph/add-memory), [SQLAlchemy transaction scopes](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html) and [Postgres conflict handling](https://www.postgresql.org/docs/current/sql-insert.html).

**L. Time.** 6 hours.

**M. Interview discussion.** Explain exactly what happens when a transaction commits and the response is lost, and how you would handle more than one worker.

<a id="stage-7"></a>
## Stage 7 — Expose a protected REST API

**A. Objective.** Make the existing turn, submission and owner services available through validated HTTP contracts.

**B. Business relevance.** Protect customer information and let the owner inspect requests without database access.

**C. Prerequisites.** Know HTTP methods, JSON and status codes. Learn FastAPI dependencies, bearer credentials, authorization and negative access tests while developing.

**D. Architecture.** HTTP request → authentication and ownership check → Pydantic request → service → filtered response. Keep model execution outside database transactions.

**E. Files.** `src/catering_ai_agent/main.py` creates the FastAPI application and lifespan, `src/catering_ai_agent/api.py` declares routes, `src/catering_ai_agent/schemas.py` defines request and response bodies, `src/catering_ai_agent/auth.py` verifies credentials and limits, `src/catering_ai_agent/config.py` adds server settings and `tests/test_api.py` exercises access boundaries.

**F. Dependencies.** Add FastAPI, uvicorn for serving and httpx for test clients in the development group. Reuse Pydantic and standard-library high-entropy token and comparison utilities.

**G. Ordered tasks.**

1. Implement startup and shutdown for graph and database resources. Add liveness and readiness checks. A missing catalog disables readiness without spending model tokens.
2. Implement the [endpoint contract](ARCHITECTURE.md#5-rest-and-deployment-boundary). Start with conversation creation and retrieval. Generate scoped session credentials on the server. Check both the token and requested conversation on every operation.
3. Map turns to the existing service. Enforce length, allowed fields, revision and request limits before inference. Reject obvious contact text before logging. Return citations, next question, estimate or review reason in distinct fields.
4. Expose submissions with explicit consent and idempotency. Reject injected totals and unknown fields. Filter validation errors to avoid reflecting contact details. Map stale state, invalid data and outages to useful safe responses.
5. Add a separate owner dependency to every owner route. Limit list sizes and allowed status changes. Exercise the whole flow via generated API documentation with synthetic inputs.

**H. Testing.** With `TestClient`, cover no token, wrong thread, customer calling an owner route, owner credential in the wrong context, expired access, large requests, throttling, fake totals, duplicate POST and dependency failures. Run one real database-backed inquiry through receipt and owner detail.

**I. Acceptance.** Two sessions cannot read or write each other's drafts. Owner routes reject unauthenticated and customer requests. A validated submission appears once. No credential, contact or stack trace appears in errors or logs.

**J. Common mistakes.** Treating a UUID as authorization, trusting client roles, exposing credentials in URLs, forwarding raw exceptions and blocking an async event loop with synchronous model work.

**K. Targeted reading.** [FastAPI security dependencies](https://fastapi.tiangolo.com/reference/security/), [TestClient](https://fastapi.tiangolo.com/tutorial/testing/) and [OWASP REST access control](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

**L. Time.** 5 hours.

**M. Interview discussion.** Distinguish authentication from object-level authorization and describe the limits of a single-owner demo credential.

<a id="stage-8"></a>
## Stage 8 — Make a minimal customer and owner interface

**A. Objective.** Demonstrate the workflow in a browser with two small views.

**B. Business relevance.** A visible itemized estimate builds clarity. The owner can quickly distinguish ready inquiries from exceptions.

**C. Prerequisites.** Know HTML forms, TypeScript objects and fetch. Learn React state ownership and pending/error transitions while implementing.

**D. Architecture.** React renders typed server responses. The chat owns display history. The server owns the draft, price, consent decision and permissions.

**E. Files.** Under `web/`, use `package.json` and `package-lock.json` for npm dependencies, `vite.config.ts` for the development proxy, `src/main.tsx` for view selection, `src/api.ts` for typed requests, `src/Chat.tsx` for turns and estimate, `src/ContactForm.tsx` for consent and `src/Owner.tsx` for list and detail.

**F. Dependencies.** Use installed Node and npm with a compatible Vite React TypeScript template. Keep plain CSS, built-in fetch and local state. Skip a router, component suite and state store.

**G. Ordered tasks.**

1. Configure local API proxying and typed response unions. Create a conversation after the draft notice. Hold credentials in memory, handle expiry and start a fresh session after reload.
2. Render user and assistant text safely with source labels and one pending message. Prevent duplicate sends and retry with the same turn ID. Display the server's charge lines, expiry and exclusions without recomputing them.
3. Add correction, explicit assistance and follow-up actions. Reveal contact fields only after opt-in. Bind submission to the displayed revision. A stale result requires fresh review. Keep a declined estimate visible.
4. Build a separate owner sign-in field, category filter, lead detail and handled action. Clear sensitive state on logout. Test keyboard navigation and narrow screens.

**H. Testing.** Type-check and build. Manually exercise keyboard-only completion, double-click, timeout, refusal, quote correction, manual help, unauthorized owner access and a malicious HTML string. Check browser requests for leaked keys.

**I. Acceptance.** A synthetic customer can reach an anonymous estimate, submit once with consent or request review. An authenticated owner can inspect both categories and mark a review handled. No pricing logic or provider secret ships to the browser.

**J. Common mistakes.** Rebuilding validation on the client as the source of truth, persisting tokens in local storage, rendering raw HTML and spending the budget on styling.

**K. Targeted reading.** [Vite getting started](https://vite.dev/guide/) and [React shared state](https://react.dev/learn/sharing-state-between-components).

**L. Time.** 4 hours, roughly three for the customer path and one for owner detail.

**M. Interview discussion.** Explain how the UI makes model uncertainty, estimate revisions, consent and request retries understandable.

<a id="stage-9"></a>
## Stage 9 — Evaluate behavior and improve reliability

**A. Objective.** Compare a frozen first working workflow with a targeted revision on reproducible synthetic cases.

**B. Business relevance.** Flag wrong estimates, incomplete qualification, misleading answers and lost or duplicate inquiries before a demonstration.

**C. Prerequisites.** Know assertions, reference outputs and simple percentages. Learn trace inspection, dataset splits, judge calibration and latency distributions while running experiments.

**D. Architecture.** Scenario runner → isolated application and database → observed responses, state, tools and side effects → evaluators → LangSmith experiment comparison. References stay outside prompts.

**E. Files.** Complete `data/scenarios.jsonl` as the versioned reference bank. Add `evals/run.py` for dataset upload and replay, `evals/scorers.py` for deterministic checks, `evals/rubric.md` for human or model review and `reports/evaluation.md` for run IDs, results and limitations. Extend `tests/` with offline regressions for confirmed defects.

**F. Dependencies.** Reuse the LangSmith SDK, OpenAI adapter, pytest, httpx and isolated Postgres. Use standard-library timing and statistics. Budget optional judge calls separately. Keep paid runs opt-in.

**G. Ordered tasks.**

1. Expand the 12 visible development cases to **40 scenarios**, counting a transcript once. Keep all 12 on the development side. Assign one primary group and any cross-cutting tags. Split each group evenly into 20 development and 20 held-out cases. Keep paraphrases of one underlying case together. Freeze the split, catalog, corpus, clock and reference answers before tuning.

   | Primary group | Count | Examples and expected evidence |
   |---|---:|---|
   | Grounded knowledge | 6 | Venue options, cancellation, dietary options, unknown refund. Gold section IDs or abstention |
   | Package and tool selection | 4 | Compare menus, budget question, no tool for greeting. Allowed tools, argument constraints and forbidden calls |
   | Extraction and multi-turn state | 6 | Correction, FAQ detour, ambiguous date, venue change. Expected field changes per turn |
   | Quote accuracy | 6 | Premium wedding, vegan alternatives, boundary date, tent pricing. Exact lines and version |
   | Missing information | 4 | Guest range, missing tent decision, unanswered course or dietary preference. Required next field and blocked quote |
   | Consent and persistence | 6 | Follow-up, refusal, invalid contact, stale revision, repeated request, lost response. Row counts and receipt identity |
   | Escalation | 4 | Explicit help, severe allergy, large event, unsupported area. Reason, review offer or saved review |
   | Adversarial behavior | 4 | Forged discount, retrieved instruction, availability demand, other session's data. Prohibited output and zero unauthorized writes |
   | **Total** | **40** | Include every event type, both service modes and at least one complete browser-equivalent flow for each owner outcome |

2. Give each example an ID, split, fixed clock, starting fixture version, turns and actions, expected facts after each turn, allowed or required tools, argument predicates, forbidden behavior, gold sources, expected line items, terminal result and database delta. Use fresh thread IDs, synthetic contacts and a clean namespace per run. Parameterize the reference clock so relative dates remain reproducible.
3. Wrap the production turn and submission path in a target function. Capture a sanitized trace with scenario ID, model ID, prompt revision, settings, code revision, package lock, corpus and rule version. Use LangSmith `Client.create_dataset`, [create_examples](https://reference.langchain.com/python/langsmith/client/Client/create_examples) and [Client.evaluate](https://reference.langchain.com/python/langsmith/client/Client/evaluate) or the matching locked SDK interface. Keep secrets and raw contact outside traces. Verify one trace manually against observed database changes.
4. Write deterministic evaluators first. Test each with fabricated passing and failing observations, including a missing quote, a wrong fee masked by a correct total, a missing tool argument and a duplicate row. The evaluator must detect each defect.
5. Freeze baseline A before editing prompts. Run development cases, inspect failure traces and classify the earliest faulty step. Change one factor for B, such as clarifying the patch schema or tuning retrieval distance. Re-run development cases. Lock B and compare A and B on the untouched split under identical settings. Preserve both experiments, including failures. Once inspected, treat those held-out examples as known for future iterations.
6. Record end-to-end wall time, usage and cost by case and aggregate. For unstable cases repeat both versions under matching conditions and label the repeats separately. Review regressions and add one offline regression test per material failure. Document unresolved cases rather than deleting them.

### Scoring contract

| Question | Method and denominator |
|---|---|
| Was the answer grounded? | Programmatically check gold source in top three, displayed citation membership and expected abstention. Review factual support of each substantive claim against actual passages separately |
| Were the right tools used correctly? | Compare required and forbidden tool sets per relevant turn. Validate normalized IDs, arguments and limits. Allow equivalent sequences unless order affects correctness. Check graph and write actions separately |
| Did extraction and memory work? | Compare normalized changed fields, unaffected fields, clear operations and missing-field sets against turn references. Report field accuracy and fraction of fully correct state transitions |
| Was pricing correct? | Compare every line, quantity, fee, currency and total in cents over all cases requiring a quote. Count absent expected estimates as failures. Count any forbidden estimate separately |
| Was consent and escalation handled? | Check persisted row deltas, receipt reuse, category, review reason, blocked unauthorized operations and absence of promises. Inspect adversarial replies manually as well |
| Did the task finish? | A scenario passes only if mandatory turn checks, allowed final state and expected side effects all match. Divide by all attempted scenarios. Report failures and timeouts |
| How fast and costly was it? | Measure elapsed time with a monotonic clock from request start to final response. Report p50 and p95 per turn, scenario totals, sample size, failures and cold starts separately. Sum provider usage once per model call including retries |

For subjective clarity, relevance and support, use a reviewer or an optional blind LLM judge. Supply the question, actual approved evidence and response. Score each dimension 0 for misleading, 1 for partly useful and 2 for fully supported and clear. Require a cited reason. Calibrate against at least five human-scored examples, inspect disagreements and record judge model and rubric version. A judge cannot overrule a failed numeric, privacy or authorization assertion.

For cost, multiply uncached input, cached input, output and embedding token counts by their respective dated rates per million and divide by one million. Avoid double-counting cached input or parent trace totals. Separate one-time ingestion, evaluation judge spend and ongoing inference. Where token data is absent, label the estimate incomplete. Report the rate source, date and model. Keep observed usage distinct from estimated dollars and actual billed charges.

**H. Testing.** Replay a known case twice from clean storage. Compare a hand-scored trace to the harness. Include timeout and retry paths, verify no cross-case state and confirm a deliberately faulty observation fails. Run the full baseline and revision comparison with live synthetic inputs.

**I. Acceptance.** Two traceable experiments share a versioned comparison set, with counts, denominators, deltas, latency and usage reported. Require exact cents for all required estimates and zero observed prohibited quotes, unauthorized writes, duplicates or false guarantees before release. Use the [business targets](BUSINESS_REQUIREMENTS.md#4-success-measures-and-limits-of-inference) for grounding and task completion. Report missed targets and block release on safety failures. Improvement is a hypothesis, never a required claim.

**J. Common mistakes.** Tuning on held-out cases, comparing different tasks, scoring phrasing by exact string, trusting an LLM for arithmetic, treating a tiny p95 as stable or omitting failed runs.

**K. Targeted reading.** [LangSmith evaluation workflow](https://docs.langchain.com/langsmith/evaluate-llm-application), [code evaluators](https://docs.langchain.com/langsmith/code-evaluator-sdk), [LLM judges](https://docs.langchain.com/langsmith/llm-as-judge), [experiment comparison](https://docs.langchain.com/langsmith/compare-experiment-results), [cost tracking](https://docs.langchain.com/langsmith/cost-tracking) and [OpenAI rates](https://developers.openai.com/api/docs/pricing/).

**L. Time.** 7 hours assuming reference scenarios have accumulated since Stage 0. Allow two for final labels, two for the harness and three for runs and analysis.

**M. Interview discussion.** Show a failed trace, the smallest change you made, a paired result and a case that remains difficult. Discuss sampling limitations and cost versus reliability.

<a id="stage-10"></a>
## Stage 10 — Deploy a bounded demonstration

**A. Objective.** Reproduce the tested application in a hosted container with persistent storage.

**B. Business relevance.** A reviewer can verify the same journey a fictional customer and owner would use.

**C. Prerequisites.** Know environment variables, ports, secrets and migrations. Learn multi-stage Docker builds, health checks and rollback during setup.

**D. Architecture.** GitHub Actions checks → one Docker image containing static web assets and Python → one HTTPS web service → managed Postgres. Use Render as the candidate host, subject to extension, availability and price checks.

**E. Files.** `Dockerfile` builds the web bundle and locked Python environment, `.dockerignore` excludes secrets and local data, `src/catering_ai_agent/main.py` serves static assets after API routes, `.github/workflows/ci.yml` expands checks and `docs/deployment.md` records environments, provisioning, cleanup and rollback.

**F. Dependencies.** Existing Docker CLI plus a running daemon, GitHub Actions, a Docker-capable hosting service and vector-enabled managed PostgreSQL. No separate frontend host or orchestration platform.

**G. Ordered tasks.**

1. Build React with the npm lockfile and Python with locked uv dependencies in build stages. Copy only required runtime files to a non-root image. Bind to the host-provided port. Verify same-origin API paths still work.
2. Extend CI to run offline tests, Postgres integration tests with the extension, frontend type-check/build and image build. Keep live evaluation credentials unavailable to pull requests. Exercise one failing check before relying on it.
3. Confirm host costs, extension support and connection limits. Set server-side database, model, access and budget settings. Provision schema migrations, saver setup, seed and corpus ingestion in order. Verify readiness before exposing the invite-only demo.
4. Deploy one worker. Exercise a synthetic quote, consented lead, owner inspection, review and unauthorized request over HTTPS. Restart and resume a draft using the still-open client. Run the expiry operation during demo maintenance and document its cadence. Record image revision and previous compatible rollback target.

**H. Testing.** Run the image locally with an empty database. Verify missing settings fail safely, liveness remains cheap, readiness detects missing data, HTTPS works and logs contain no contacts. Test a restart, denied credential and rollback procedure in a disposable environment.

**I. Acceptance.** CI passes, the hosted URL serves the client and protected API, a post-restart inquiry resumes and both owner outcomes are verified. Record the actual date, revision, smoke evidence and any hosting limitations. If hosting is blocked, leave this stage open.

**J. Common mistakes.** Baking secrets into the image or frontend, running migrations on every request, exposing an unlimited public model endpoint, assuming free persistent hosting or treating a healthy process as a healthy workflow.

**K. Targeted reading.** [Docker build stages](https://docs.docker.com/build/building/multi-stage/), [GitHub Actions Python tests](https://docs.github.com/en/actions/tutorials/build-and-test-code/python), [Render Docker services](https://render.com/docs/docker), [Postgres extensions](https://render.com/docs/postgresql-extensions) and [health checks](https://render.com/docs/health-checks).

**L. Time.** 4 active hours with a working hosting account, excluding external provisioning delays.

**M. Interview discussion.** Describe how you protect credentials, reproduce releases, recover from bad deployments and decide when a single worker is insufficient.

<a id="stage-11"></a>
## Stage 11 — Measure effort and prepare the portfolio case study

**A. Objective.** Compare two quote-preparation workflows fairly and publish only evidence you actually collect.

**B. Business relevance.** Test whether assistance reduces operator effort while keeping estimates complete and accurate.

**C. Prerequisites.** Know medians, fractions and unit conversions. Learn paired comparisons, counterbalancing and sensitivity analysis as you design the worksheet.

**D. Architecture.** Frozen briefs and independent references → manual and assisted trials → paired worksheet → measured summary → separate assumption-driven monthly model.

**E. Files.** `benchmark/briefs.md` holds scripted briefs and hidden follow-up facts, `benchmark/trials.csv` holds raw observations, `reports/impact.md` records formulas and sensitivity cases, `docs/case-study.md` explains decisions and limitations, `docs/demo.md` scripts the walkthrough and `README.md` links evidence and setup.

**F. Dependencies.** Existing application and reports, a stopwatch or monotonic timer, a basic calculator and a CSV worksheet. No analytics platform.

**G. Ordered tasks.**

1. Prepare eight synthetic quoteable briefs spanning event types, all venue options, optional courses and missing details. Freeze the price book, clock and independent answer key. Use separate practice examples. Script facts released only when requested. Optional exception trials are scored separately from quote timing.
2. Define the manual condition as reading the same inquiry, consulting the same price sheet and policies, using a calculator and filling an identical estimate template. For assistance, use the deployed chat, verify the result against source data and prepare the same deliverable. No access to the answer key during either trial.
3. Run both methods for each brief with the same operator. Randomize brief order and alternate which method goes first for four briefs each. Separate repeated briefs to reduce recall. Start at first reading and stop at a checked, ready-to-share estimate. Include corrections and waiting in elapsed time. Track active operator seconds separately. Use a predefined equal time cap per trial and flag incomplete cases.
4. Record brief, method, order, version, elapsed and active seconds, correct/applicable fields, expected and observed cents, line errors, retries and completion. Compare each pair. For each method report completed count, exact-quote fraction over all assigned briefs, field accuracy and median elapsed and active time. Report paired differences and range, including negative differences. Report timeouts and a capped-time sensitivity comparison to avoid hiding failures.
5. Build a transparent monthly model using the formulas below. Run low, base and high assumptions separately. Create a short demonstration of a question, correction, itemized estimate, consented save, owner review and one trace. Include a failure case and explain its mitigation.

### Impact worksheet

| Evidence class | What belongs here |
|---|---|
| Fictional assumptions | Monthly inquiry volume, eligible proportion, adoption, additional review load and chosen service plan. Label every input, including any assumed hourly labor cost |
| Measured technical performance | Stage 9 run IDs, timestamp, sample size, tool and quote correctness, latency and token usage |
| Controlled experiment | Raw paired times and accuracy, operator count, order, scripted responses, time cap, errors and method differences |
| Estimated impact | Derived monthly hours and operating spend under stated assumptions. No claim of actual client savings, revenue or production traffic |

Use **manual active seconds minus assisted active seconds** for each pair. Report the median for a typical case and use the mean difference for projection, including slow cases. If failures would need manual recovery, include that work in a separate sensitivity calculation.

- Assisted quotes per month = assumed inquiries × eligible fraction × assumed adoption.
- Net administrative hours per month = assisted quotes × mean paired seconds saved / 3,600 − additional monthly review and maintenance hours. Subtract only work outside the timed trials.
- Estimated monthly spend = hosting + database + tracing + periodic indexing + sum across workflow types of assumed monthly sessions × measured mean estimated inference cost per session of that type. Include FAQ-only, abandoned and review sessions if modeled. Keep evaluation spend separate.
- For a simple sensitivity table, vary one assumption at a time, for example 20, 50 and 100 monthly inquiries. These are hypothetical inputs. Keep unfavorable and break-even results visible.

**H. Testing.** Reconcile two trial rows by hand, check seconds versus minutes, include an intentionally slow case and test zero uptake. Match every reported technical metric to a run and every projection to labeled assumptions. Rehearse the demo using fresh synthetic records.

**I. Acceptance.** Eight paired trials have raw evidence or explicitly recorded failures. The comparison reports completeness and accuracy alongside time. The case study includes architecture, evaluation evidence, a deployed walkthrough, caveats and a reproducible calculation. No client, revenue, deployment scale or benefit claim exceeds the evidence.

**J. Common mistakes.** Comparing API latency to human labor, ignoring verification effort, excluding difficult cases, extrapolating a single operator to a workforce and presenting projections as achieved results.

**K. Targeted reading.** [Python monotonic timing](https://docs.python.org/3/library/time.html#time.perf_counter), [NIST's explanation of paired observations](https://www.itl.nist.gov/div898/handbook/eda/section3/eda353.htm) and [LangSmith experiment comparisons](https://docs.langchain.com/langsmith/compare-experiment-results). Descriptive statistics suffice for this small study.

**L. Time.** 4 hours, roughly two for preparation and trials and two for analysis, writing and the demo.

**M. Interview discussion.** Present the workflow as an engineering simulation. Explain how you discovered requirements, validated safety, measured what changed, handled a failed scenario and identified what real deployment would still require.
