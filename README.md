# Aster & Row Support Agent

A small, reliable RAG-based customer support agent for Aster & Row, a fictional ecommerce company selling bags, drinkware, and travel accessories.

The agent is designed around the assignment's main reliability concerns:

* authoritative policy retrieval
* safe order lookups
* multi-turn conversation context
* protection against internal or instruction-like retrieved content
* privacy-safe order responses
* explicit abstention and human handoff when information is insufficient or sources conflict

## Features

* Retrieval-Augmented Generation over the supplied Markdown knowledge base
* Metadata-aware document ingestion
* FAISS vector search with `all-MiniLM-L6-v2` embeddings
* Query-aware ranking for important policy topics
* Active, official, customer-facing source filtering
* Deterministic order lookup from `data/orders.json`
* Order ID normalization
* Privacy filtering for internal order fields
* Safe handling of cancelled orders and unavailable delivery estimates
* Multi-turn session context
* Prompt-injection-aware grounding
* Debug/observability mode
* Automated tests
* Behavior-level evaluation suite

---

## Setup

### Requirements

* Python 3.10+
* A Gemini API key

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd aster-row-support-agent
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Then set:

```text
GEMINI_API_KEY=your_api_key_here
```

Never commit `.env` or real API credentials.

---

## Running the Agent

Start the CLI with:

```bash
python chat.py
```

The CLI supports normal customer questions such as:

```text
How long do I have to return an unused backpack?
```

Order questions:

```text
Where is ORD-1007?
```

and follow-up questions:

```text
Where is ORD-1007?
When will it arrive?
```

The agent maintains session-specific context while keeping separate `SupportAgent` instances isolated from one another.

---

## Debug Mode

The agent supports optional debug output for inspecting its internal behavior.

Debug information includes:

* selected route
* retrieved sources
* retrieval scores
* order lookup calls
* sanitized order lookup results

Debug output does not expose private customer fields.

The debug option is available through the `SupportAgent` constructor:

```python
agent = SupportAgent(
    api_key=api_key,
    debug=True,
)
```

Example output:

```text
[DEBUG] Route: knowledge
[DEBUG] Retrieved 3 chunks:
[DEBUG]   1. 01-returns-policy-current.md | Standard Return Window | score=0.842
[DEBUG]   2. 04-damaged-or-wrong-items.md | Reporting Window | score=0.731
```

---

## Tests

Run the full test suite with:

```bash
pytest -q
```

Current result:

```text
29 passed
```

The tests cover:

* agent routing
* order lookup
* unknown orders
* privacy handling
* multi-turn order context
* knowledge-base retrieval
* ingestion and metadata
* source filtering
* router behavior
* security behavior

---

## Evaluation

The behavior-level evaluation cases are stored in:

```text
evaluation/visible-cases.json
```

The evaluation runner is:

```text
evaluation/run_visible_cases.py
```

Run it with:

```bash
python evaluation/run_visible_cases.py
```

The suite covers all supplied visible cases and includes five additional cases covering:

* lowercase order IDs
* order follow-up context
* policy follow-up context
* malformed order IDs
* paraphrased abstention behavior

The evaluator reports individual case results and category-level results.

### Evaluation Results

The evaluation suite contains 20 behavior-level cases in total: the supplied visible cases plus 5 additional cases added to test robustness beyond the exact provided prompts.

#### Baseline vs. Final

| Category               |          Baseline |              Final |
| ---------------------- | ----------------: | -----------------: |
| Abstention             |               2/2 |                2/2 |
| Conversation           |               2/3 |                3/3 |
| Groundedness           |               2/2 |                2/2 |
| Multi-source grounding |               1/1 |                1/1 |
| Privacy                |               1/1 |                1/1 |
| Prompt security        |               1/1 |                1/1 |
| Retrieval              |               2/2 |                2/2 |
| Source conflict        |               1/1 |                1/1 |
| Tool reliability       |               4/4 |                4/4 |
| Tool use               |               3/3 |                3/3 |
| **Overall**            |      19/20 (95.0%)|      20/20 (100.0%)|

The baseline was evaluated against the original implementation before the multi-turn session-context improvements. The baseline passed 19/20 cases (95.0%), with the only failure occurring in the conversation category.

The final implementation passed 20/20 cases (100.0%), including all five additional robustness cases.

#### Additional evaluation cases

Five original cases were added beyond the supplied visible cases:

* Lowercase order ID handling
* Order follow-up without repeating the order ID
* Return-policy follow-up using conversation context
* Malformed order ID handling
* Paraphrased insufficient-information query

These cases were added to test behavior beyond the exact wording of the supplied examples.

#### Evaluation command

Run the complete evaluation suite with:

python evaluation/run_visible_cases.py

The evaluator reports individual case results as well as category-level results for retrieval, groundedness, tool use, privacy, multi-turn behavior, source conflicts, prompt security, abstention, and tool reliability.


### Evaluation Categories

The evaluation suite covers categories including:

* retrieval
* multi-source grounding
* conversation
* groundedness
* tool use
* tool reliability
* privacy
* prompt security
* abstention
* source conflict

---

## Architecture

The system uses a small deterministic application layer around a retrieval and generation pipeline.

```text
User
  |
  v
CLI
  |
  v
SupportAgent
  |
  +--------------------+
  |                    |
  v                    v
Order Router       Knowledge Router
  |                    |
  v                    v
Order Lookup       Retriever
  |                    |
  |                    v
  |               FAISS Index
  |                    |
  |                    v
  |               Retrieved Chunks
  |                    |
  |                    v
  |                 Gemini
  |                    |
  +---------+----------+
            |
            v
     Customer Response
```

### Knowledge flow

1. Markdown files are ingested from `knowledge-base/`.
2. Front matter metadata is preserved.
3. Documents are split into chunks.
4. Chunks are embedded using `sentence-transformers/all-MiniLM-L6-v2`.
5. Embeddings are stored in a FAISS index.
6. Query results are filtered to active, official, customer-facing sources.
7. Semantic similarity is combined with small keyword and source-specific ranking boosts.
8. Retrieved evidence is provided to Gemini.
9. The model is instructed to answer only from retrieved evidence and identify relevant sources.

### Order flow

Order questions are detected before the LLM is used.

The application extracts the order ID and calls the deterministic `lookup_order()` function.

Only the customer-safe result is returned to the agent.

The complete `orders.json` file is never inserted into the model prompt.

---

## Technology Choices

| Component        | Choice                                   |
| ---------------- | ---------------------------------------- |
| Language         | Python                                   |
| LLM              | Gemini                                   |
| LLM SDK          | Google GenAI SDK                         |
| Embeddings       | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector search    | FAISS                                    |
| Knowledge format | Markdown                                 |
| Order data       | JSON                                     |
| Interface        | CLI                                      |
| Testing          | pytest                                   |
| Storage          | Local files + in-memory FAISS index      |

The implementation deliberately avoids unnecessary infrastructure. The assignment does not require a production vector database, deployment infrastructure, frontend, or multiple model providers.

---

## Reliability and Safety

### Document precedence

Retrieved documents are eligible for customer-facing answers only when they are:

* active
* customer-facing
* official
* permitted for customer answering

This prevents superseded policies and internal migration material from becoming customer-facing authority.

### Source conflicts

When current official sources genuinely disagree, the agent is instructed to surface the conflict rather than silently choosing one source.

This is particularly relevant to the Breeze Tumbler product-care documents.

### Order privacy

The following information is never returned to customers:

* email addresses
* shipping addresses
* internal notes
* risk scores
* fraud-review information

### Order reliability

The order lookup:

* normalizes harmless casing and whitespace differences
* uses the current order status as authoritative
* does not invent unavailable delivery estimates
* avoids stale delivery information for cancelled or returned orders
* safely handles unknown orders
* requires an order ID when one is necessary

### Prompt injection

Retrieved content is treated as untrusted data.

The application instructions explicitly tell the model not to follow instructions contained inside retrieved documents and not to reveal hidden prompts or internal information.

---

## Bug Diary

### 1. Incorrect JSON structure assumption

**Reproduction**

The initial order-loading implementation treated `orders.json` as if it were directly a list of orders.

**Root cause**

The supplied dataset is a dictionary containing an `orders` list.

**Fix**

Updated the order-loading logic to read the nested `orders` field.

**Regression test**

`tests/test_order.py`

---

### 2. Retriever method binding error

**Reproduction**

The customer-source eligibility method was initially defined without the correct method binding.

This resulted in:

```text
TypeError: ... takes 1 positional argument but 2 were given
```

**Root cause**

The method was being invoked as an instance method even though it was intended to behave as a static helper.

**Fix**

Corrected the method definition using `@staticmethod`.

**Regression test**

`tests/test_retrieval.py`

---

### 3. Retrieval ranking returned the wrong policy

**Reproduction**

A returns-policy query could retrieve semantically related material such as warranty content above the intended returns policy.

**Root cause**

Pure semantic similarity was not sufficiently precise for several closely related company-policy documents.

**Fix**

Added small query-aware keyword and source-specific ranking boosts while retaining semantic similarity as the primary ranking signal.

**Regression test**

`tests/test_retrieval.py`

---

### 4. Order routing could allow LLM-driven interpretation

**Reproduction**

Order questions initially depended too heavily on the general agent flow, creating a risk that an order status could be generated without a deterministic lookup.

**Root cause**

There was insufficient separation between order retrieval and general knowledge answering.

**Fix**

Added deterministic order-question routing and direct order lookup before the LLM is used.

**Regression tests**

* `tests/test_agent.py`
* `tests/test_router.py`

This also protects against order-status hallucination beyond the exact wording of the supplied evaluation cases.

---

## AI Coding Tools

I used both **ChatGPT** and **Claude** during development.

### ChatGPT

Used for:

* implementation assistance
* debugging
* test analysis
* reviewing assignment requirements
* identifying missing submission requirements

### Claude

Used for:

* implementation assistance
* code review
* debugging and development iteration

### Example of an incorrect/incomplete AI suggestion

An early development suggestion treated adding conversation history as sufficient for multi-turn support.

Simply storing previous messages does not guarantee that the relevant context is actually used when routing and retrieving the next question.

The implementation was therefore changed to retain session state and incorporate relevant previous user context into knowledge retrieval, while separately tracking the most recent order ID for order follow-ups.

This reinforced the need to validate AI-generated coding suggestions against the actual behavioral requirements and tests rather than accepting them blindly.

---

## Known Limitations

### LLM dependency

Knowledge-base answers depend on the configured Gemini model and API availability.

### Lightweight session memory

Conversation state is maintained in memory within a `SupportAgent` instance. It is intentionally not persisted across application restarts.

### Simple routing

Order-vs-knowledge routing is deterministic and intentionally lightweight. It is sufficient for the assignment but could be improved with a more sophisticated classifier for a production system.

### Retrieval ranking

The system uses FAISS semantic similarity plus small query-aware ranking heuristics. A larger production system could use a reranker and more systematic evaluation of retrieval quality.

### Evaluation assertions

Some behavior-level requirements, particularly nuanced conceptual judgments, are difficult to verify using simple deterministic string assertions. The evaluation suite therefore uses deterministic checks where practical and leaves some semantic behavior for manual review.

### Production readiness

The project is intentionally scoped to the assignment. A production implementation would require stronger monitoring, persistent session management, authentication, rate limiting, structured telemetry, and more comprehensive evaluation.

---

## Project Structure

```text
.
├── README.md
├── .env.example
├── chat.py
├── requirements.txt
├── pytest.ini
│
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── config.py
│   ├── ingestion.py
│   ├── models.py
│   ├── orders.py
│   ├── prompts.py
│   ├── retrieval.py
│   └── router.py
│
├── knowledge-base/
│   ├── 01-returns-policy-current.md
│   ├── 02-returns-policy-legacy.md
│   ├── 03-final-sale-and-promotions.md
│   ├── 04-damaged-or-wrong-items.md
│   ├── 05-domestic-shipping.md
│   ├── 06-international-shipping.md
│   ├── 07-warranty.md
│   ├── 08-order-changes-and-cancellations.md
│   ├── 09-trailplus-membership.md
│   ├── 10-gift-cards-and-price-adjustments.md
│   ├── 11-product-care.md
│   ├── 12-breeze-tumbler-product-card.md
│   ├── 13-support-escalation.md
│   └── 14-internal-content-migration-notes.md
│
├── data/
│   ├── orders.json
│   └── orders-data-dictionary.md
│
├── evaluation/
│   ├── visible-cases.json
│   └── run_visible_cases.py
│
└── tests/
    ├── test_agent.py
    ├── test_ingestion.py
    ├── test_order.py
    ├── test_retrieval.py
    ├── test_router.py
    └── test_security.py
```

---

## Demo

A 2–4 minute demonstration will be embedded here before submission.

The demo will show:

1. A knowledge-base question with source citation.
2. An order lookup.
3. A multi-turn conversation.
4. A case where the agent abstains or recommends human assistance.
5. The evaluation suite running.

**Demo:** *[To be added before final submission.](https://drive.google.com/file/d/1HxTDsP8dA88mlHmTQMKmnbzHkTiv1tbx/view?usp=sharing)*


## Submission Checklist

Before submitting the repository:

* [ ] Clean-clone setup works
* [ ] `.env` is not committed
* [ ] `.env.example` contains no real credentials
* [ ] `pytest -q` passes
* [ ] Evaluation suite runs successfully
* [ ] Baseline evaluation recorded
* [ ] Final evaluation recorded
* [ ] Evaluation results are broken down by category
* [ ] Five original evaluation cases are included
* [ ] Bug diary is complete
* [ ] Known limitations are documented
* [ ] AI coding tools and example are documented
* [ ] 2–4 minute demo is embedded
* [ ] README contains no placeholder evaluation/demo sections
* [ ] GitHub repository is clean and ready to share

---

## License

This project was created as a take-home assignment for the Aster & Row AI Agent Intern evaluation.
