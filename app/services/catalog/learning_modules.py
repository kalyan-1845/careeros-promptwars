"""Curated learning modules and mastery quizzes across all 5 tracks."""

from typing import Any, Final

from app.models.schemas import CareerTrackId

LEARNING_MODULES: Final[dict[CareerTrackId, tuple[dict[str, Any], ...]]] = {
    "ai_ml_engineer": (
        {
            "skill": "PyTorch",
            "summary": "Master autograd, tensor broadcasting, custom Datasets, and training loops.",
            "resources": [
                {"title": "PyTorch Official 60-Minute Blitz", "url": "https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html"},
                {"title": "Andrej Karpathy - Neural Networks: Zero to Hero", "url": "https://karpathy.ai/zero-to-hero.html"},
            ],
            "questions": [
                {
                    "id": "aiml-pt-1",
                    "prompt": "Why do we call optimizer.zero_grad() before loss.backward() in PyTorch?",
                    "options": [
                        "PyTorch accumulates gradients by default across backward passes",
                        "It resets the model weights to random initialization",
                        "It moves tensors from CPU to GPU memory",
                        "It disables dropout layers during training",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-pt-2",
                    "prompt": "What does torch.no_grad() achieve during validation/inference?",
                    "options": [
                        "Increases learning rate automatically",
                        "Disables autograd graph tracking, saving memory and compute",
                        "Converts float32 tensors to int8 quantization",
                        "Shuffles the validation dataloader",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "aiml-pt-3",
                    "prompt": "Why call model.eval() before running inference on a trained network?",
                    "options": [
                        "To compile CUDA kernels permanently",
                        "To switch Dropout and BatchNorm into deterministic inference behavior",
                        "To clear optimizer momentum buffers",
                        "To export weights to ONNX automatically",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "RAG & Vector DBs",
            "summary": "Build high-precision retrieval with semantic chunking, hybrid search, and rerankers.",
            "resources": [
                {"title": "Pinecone Learning Center - What is RAG?", "url": "https://www.pinecone.io/learn/retrieval-augmented-generation/"},
                {"title": "Hugging Face Open-Source AI Cookbook (RAG)", "url": "https://huggingface.co/learn/cookbook/rag_evaluation"},
            ],
            "questions": [
                {
                    "id": "aiml-rag-1",
                    "prompt": "Why combine BM25 keyword search with dense vector embeddings (hybrid search)?",
                    "options": [
                        "Dense vectors alone struggle with exact IDs, acronyms, and rare product codes",
                        "BM25 removes the need for an LLM prompt",
                        "Hybrid search skips document chunking altogether",
                        "It guarantees zero LLM token cost",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-rag-2",
                    "prompt": "What is the main trade-off of making RAG chunks too small (e.g., 40 tokens)?",
                    "options": [
                        "Embedding APIs reject chunks under 100 tokens",
                        "Loss of surrounding context, causing fragmented answers",
                        "Vector databases cannot index small chunks",
                        "Precision always drops to zero",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "aiml-rag-3",
                    "prompt": "What role does a cross-encoder reranker play in a two-stage RAG pipeline?",
                    "options": [
                        "It generates final PDF exports",
                        "It scores query-document pairs jointly on top-K candidates for higher relevance",
                        "It replaces the vector database completely",
                        "It compresses images inside documents",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "LLM Evaluation",
            "summary": "Measure faithfulness, answer relevance, latency, and guard against prompt regressions.",
            "resources": [
                {"title": "Hamel Husain - Your AI Product Needs Evals", "url": "https://hamel.dev/blog/posts/evals/"},
                {"title": "Ragas Documentation - RAG Evaluation Metrics", "url": "https://docs.ragas.io/"},
            ],
            "questions": [
                {
                    "id": "aiml-eval-1",
                    "prompt": "What does 'faithfulness' (groundedness) measure in a RAG evaluation?",
                    "options": [
                        "Whether the response uses polite tone",
                        "Whether every factual claim in the answer is supported by retrieved context",
                        "How fast the first token streams",
                        "How many citations appear in the footer",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "aiml-eval-2",
                    "prompt": "Why should teams pair LLM-as-a-judge with deterministic assertions?",
                    "options": [
                        "Deterministic checks reliably catch schema, latency, and citation format breaks",
                        "LLM judges cannot read JSON strings",
                        "Deterministic checks train a new foundation model",
                        "It eliminates the need for test cases",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-eval-3",
                    "prompt": "When deploying a prompt update, what prevents silent quality regressions?",
                    "options": [
                        "Increasing temperature to 1.5",
                        "Running CI evals against a curated golden dataset before merge",
                        "Removing system instructions",
                        "Disabling response caching",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "Python",
            "summary": "Write clean Pythonic code using generators, type hints, async I/O, and vectorized NumPy.",
            "resources": [
                {"title": "Python Official Docs - Data Structures", "url": "https://docs.python.org/3/tutorial/datastructures.html"},
            ],
            "questions": [
                {
                    "id": "aiml-py-1",
                    "prompt": "Why prefer a Python generator expression over a list comprehension for streaming large datasets?",
                    "options": [
                        "Generators yield items lazily one at a time, keeping memory usage constant",
                        "Generators compile directly to CUDA kernels",
                        "List comprehensions cannot iterate over files",
                        "Generators automatically parallelize across GPUs",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-py-2",
                    "prompt": "What bug occurs when using a mutable list `items=[]` as a Python default function argument?",
                    "options": [
                        "Python raises a SyntaxError on startup",
                        "The same list object is shared across all calls that omit the argument",
                        "The list is converted to a tuple automatically",
                        "Garbage collection deletes the function",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "aiml-py-3",
                    "prompt": "Why use vectorized NumPy operations instead of nested Python `for` loops for cosine similarity?",
                    "options": [
                        "NumPy dispatches contiguous C/SIMD array routines without per-element Python overhead",
                        "Python loops cannot multiply floating-point numbers",
                        "NumPy skips floating-point precision completely",
                        "Vectorization disables garbage collection permanently",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "FastAPI",
            "summary": "Build typed async inference endpoints with Pydantic validation, timeouts, and clean error handling.",
            "resources": [
                {"title": "FastAPI Official User Guide", "url": "https://fastapi.tiangolo.com/tutorial/"},
            ],
            "questions": [
                {
                    "id": "aiml-fa-1",
                    "prompt": "What does FastAPI return automatically when an incoming JSON body violates a Pydantic Field constraint?",
                    "options": [
                        "HTTP 200 OK with empty JSON",
                        "HTTP 422 Unprocessable Entity with structured validation details",
                        "HTTP 301 Permanent Redirect",
                        "HTTP 500 Internal Server Error with raw stack trace",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "aiml-fa-2",
                    "prompt": "Why avoid blocking synchronous `time.sleep()` or heavy CPU loops directly inside an `async def` route?",
                    "options": [
                        "It stalls the single asyncio event loop, blocking concurrent requests",
                        "FastAPI rejects `async def` functions with `sleep`",
                        "It clears the Pydantic schema cache",
                        "It forces HTTP/1.0 downgrade",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-fa-3",
                    "prompt": "What is the role of `Depends()` in FastAPI routes?",
                    "options": [
                        "Compiling TypeScript frontend bundles",
                        "Declarative dependency injection for shared auth, config, and DB sessions",
                        "Automatically scaling Kubernetes pods",
                        "Encrypting static CSS assets",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "Docker",
            "summary": "Package reproducible ML inference services with slim multi-stage images, non-root users, and healthchecks.",
            "resources": [
                {"title": "Docker Official Getting Started Guide", "url": "https://docs.docker.com/get-started/"},
            ],
            "questions": [
                {
                    "id": "aiml-dk-1",
                    "prompt": "Why copy `requirements.txt` and run `pip install` before `COPY . .` in a Dockerfile?",
                    "options": [
                        "To leverage Docker layer caching so code edits don't reinstall all packages",
                        "Because Docker forbids copying Python files first",
                        "To skip building the final image",
                        "To expose port 8080 automatically",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-dk-2",
                    "prompt": "Why include a `.dockerignore` file excluding `.venv`, `.git`, and `.env`?",
                    "options": [
                        "To speed up build context transfer and prevent leaking local secrets into image layers",
                        "To delete unused containers automatically",
                        "To enable GPU passthrough",
                        "To replace `HEALTHCHECK` instructions",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "aiml-dk-3",
                    "prompt": "What security risk does running a container as a non-root `USER` mitigate?",
                    "options": [
                        "Limits blast radius if an attacker achieves code execution inside the container",
                        "Eliminates the need for HTTPS",
                        "Prevents memory leaks in Python",
                        "Compresses model weights by 50%",
                    ],
                    "correct_index": 0,
                },
            ],
        },
    ),
    "fullstack_cloud": (
        {
            "skill": "TypeScript",
            "summary": "Write type-safe contracts, discriminated unions, and async error-resilient modules.",
            "resources": [
                {"title": "TypeScript Official Handbook", "url": "https://www.typescriptlang.org/docs/handbook/intro.html"},
                {"title": "Total TypeScript - Beginners Tutorial", "url": "https://www.totaltypescript.com/tutorials/beginners-typescript"},
            ],
            "questions": [
                {
                    "id": "fsc-ts-1",
                    "prompt": "Why prefer `unknown` over `any` for external JSON payloads?",
                    "options": [
                        "`unknown` forces runtime narrowing/validation before accessing properties",
                        "`unknown` skips TypeScript compilation completely",
                        "`unknown` automatically serializes dates",
                        "`any` is disallowed in browsers",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-ts-2",
                    "prompt": "What makes discriminated unions ideal for API loading/error UI states?",
                    "options": [
                        "They reduce bundle size by 90%",
                        "TypeScript exhaustively narrows valid fields per state tag, preventing impossible states",
                        "They replace CSS media queries",
                        "They run SQL queries at compile time",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "fsc-ts-3",
                    "prompt": "What does `strictNullChecks` catch at compile time?",
                    "options": [
                        "Slow network calls",
                        "Potential null or undefined dereferences before runtime crashes",
                        "Missing CSS classes",
                        "Docker port conflicts",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "PostgreSQL",
            "summary": "Design normalized schemas, composite indexes, transactions, and inspect query plans.",
            "resources": [
                {"title": "Use The Index, Luke - SQL Indexing Guide", "url": "https://use-the-index-luke.com/"},
                {"title": "PostgreSQL Official Tutorial", "url": "https://www.postgresql.org/docs/current/tutorial.html"},
            ],
            "questions": [
                {
                    "id": "fsc-pg-1",
                    "prompt": "Which command shows actual execution times and whether an index scan was used?",
                    "options": [
                        "DESCRIBE TABLE",
                        "EXPLAIN ANALYZE",
                        "SHOW INDEXES",
                        "VACUUM FULL",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "fsc-pg-2",
                    "prompt": "Why does an N+1 query problem hurt API p95 latency?",
                    "options": [
                        "It executes 1 parent query plus N separate round-trip queries per child row",
                        "It deletes foreign keys during transactions",
                        "It locks the database into single-user mode",
                        "It disables connection pooling permanently",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-pg-3",
                    "prompt": "In a composite B-tree index on (tenant_id, created_at), which filter benefits most?",
                    "options": [
                        "Filtering by created_at alone",
                        "Filtering by tenant_id or (tenant_id AND created_at)",
                        "ILIKE '%pattern%' leading wildcard search",
                        "Sorting random UUIDs without WHERE",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "AWS / Cloud CI/CD",
            "summary": "Automate build/test/deploy pipelines, container healthchecks, and cloud observability.",
            "resources": [
                {"title": "GitHub Actions Official Quickstart", "url": "https://docs.github.com/en/actions/quickstart"},
                {"title": "AWS Well-Architected Framework", "url": "https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html"},
            ],
            "questions": [
                {
                    "id": "fsc-cld-1",
                    "prompt": "Why use multi-stage Docker builds for production web services?",
                    "options": [
                        "To exclude build compilers/dev dependencies, shrinking image size and attack surface",
                        "To bypass container port mapping",
                        "To avoid writing requirements.txt",
                        "To run two databases inside one PID",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-cld-2",
                    "prompt": "How should API secrets be injected into a cloud deployment?",
                    "options": [
                        "Committed inside .env in the public Git repository",
                        "Provided via secret manager / runtime environment variables",
                        "Hardcoded inside frontend JavaScript bundles",
                        "Passed in URL query parameters",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "fsc-cld-3",
                    "prompt": "What is the purpose of a /health readiness endpoint behind a load balancer?",
                    "options": [
                        "To cache static images",
                        "To route traffic only to healthy instances ready to serve requests",
                        "To bypass TLS certificates",
                        "To reset user sessions on deploy",
                    ],
                    "correct_index": 1,
                },
            ],
        },
        {
            "skill": "React",
            "summary": "Build accessible, predictable React interfaces with clean state boundaries and memoized effects.",
            "resources": [
                {"title": "React Official Learn Guide", "url": "https://react.dev/learn"},
            ],
            "questions": [
                {
                    "id": "fsc-react-1",
                    "prompt": "Why should list items in React use stable unique `key` props instead of array indexes when items reorder?",
                    "options": [
                        "Stable keys let React reconcile DOM nodes and preserve component state accurately",
                        "Array indexes cause TypeScript syntax errors",
                        "Keys encrypt component props in localStorage",
                        "React refuses to render lists without numeric keys",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-react-2",
                    "prompt": "What happens if an async `fetch` inside `useEffect` lacks an `AbortController` cleanup?",
                    "options": [
                        "Out-of-order responses after fast navigation can overwrite newer state or leak updates",
                        "The browser blocks all future HTTP requests",
                        "CSS Grid layouts stop responding",
                        "React automatically retries 10 times",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-react-3",
                    "prompt": "Why derive computed values during render instead of duplicating them into separate `useState`?",
                    "options": [
                        "It avoids stale sync bugs and eliminates redundant re-render cycles",
                        "Derived variables cannot be passed as props",
                        "`useState` only accepts numbers",
                        "It disables browser event bubbling",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Node.js / FastAPI",
            "summary": "Architect non-blocking backend APIs with schema validation, rate limits, and clean error contracts.",
            "resources": [
                {"title": "FastAPI Async & Concurrency Guide", "url": "https://fastapi.tiangolo.com/async/"},
            ],
            "questions": [
                {
                    "id": "fsc-api-1",
                    "prompt": "Why enforce server-side request validation even when the frontend form already validates inputs?",
                    "options": [
                        "Clients can be bypassed directly via curl or tampered payloads",
                        "Frontend validation slows down PostgreSQL indexes",
                        "Browsers strip JSON headers on POST requests",
                        "Server validation replaces HTTPS",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-api-2",
                    "prompt": "What HTTP status code and header should a rate limiter return when a client exceeds its quota?",
                    "options": [
                        "200 OK with empty body",
                        "429 Too Many Requests with a Retry-After header",
                        "404 Not Found with Set-Cookie",
                        "502 Bad Gateway",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "fsc-api-3",
                    "prompt": "Why use cursor-based pagination over large `OFFSET` pagination on high-write tables?",
                    "options": [
                        "Cursor pagination avoids scanning skipped rows and prevents duplicate/skipped items on inserts",
                        "OFFSET queries are invalid in PostgreSQL",
                        "Cursors automatically cache HTML templates",
                        "OFFSET deletes old rows",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Docker",
            "summary": "Orchestrate local and production services reliably with Compose, healthchecks, and isolated networks.",
            "resources": [
                {"title": "Docker Compose Official Docs", "url": "https://docs.docker.com/compose/"},
            ],
            "questions": [
                {
                    "id": "fsc-dk-1",
                    "prompt": "In Docker Compose, why use `depends_on` with `condition: service_healthy` for a database?",
                    "options": [
                        "It waits until the database passes its healthcheck before starting the API container",
                        "It shares host RAM directly without limits",
                        "It merges both services into one container",
                        "It disables volume persistence",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-dk-2",
                    "prompt": "Why attach a named volume to a PostgreSQL container during local development?",
                    "options": [
                        "Data persists across container restarts and rebuilds",
                        "Named volumes automatically deploy to AWS",
                        "PostgreSQL cannot start without Docker Hub login",
                        "It encrypts SQL queries in transit",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "fsc-dk-3",
                    "prompt": "Why prefer `python:3.12-slim` or Alpine/distroless base images over full OS images?",
                    "options": [
                        "Smaller image footprint, faster CI pulls, and fewer OS CVEs",
                        "Full OS images cannot run uvicorn",
                        "Slim images include a built-in Redis server",
                        "They bypass container port binding",
                    ],
                    "correct_index": 0,
                },
            ],
        },
    ),
    "data_analytics": (
        {
            "skill": "SQL",
            "summary": "Write clean CTEs, window functions, cohort retention tables, and dedup queries.",
            "resources": [
                {"title": "Mode SQL Tutorial (Intermediate & Window Functions)", "url": "https://mode.com/sql-tutorial/"},
                {"title": "SQLBolt Interactive Exercises", "url": "https://sqlbolt.com/"},
            ],
            "questions": [
                {
                    "id": "da-sql-1",
                    "prompt": "How do window functions (e.g., ROW_NUMBER() OVER) differ from GROUP BY?",
                    "options": [
                        "Window functions compute values across partitions without collapsing individual rows",
                        "Window functions delete duplicate rows automatically",
                        "GROUP BY cannot be used with COUNT()",
                        "Window functions only work in NoSQL databases",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-sql-2",
                    "prompt": "When joining orders to users where some users have 0 orders, which join keeps all users?",
                    "options": [
                        "INNER JOIN",
                        "LEFT JOIN from users to orders",
                        "CROSS JOIN",
                        "SELF JOIN",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "da-sql-3",
                    "prompt": "Why avoid filtering a LEFT JOIN's right-table column in the WHERE clause instead of ON?",
                    "options": [
                        "It converts the LEFT JOIN effectively into an INNER JOIN, dropping unmatched rows",
                        "SQL syntax forbids WHERE with LEFT JOIN",
                        "It doubles all numeric sums",
                        "It forces full disk formatting",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "dbt / Data Modeling",
            "summary": "Structure staging and mart layers with star schemas, tests, and clear grain.",
            "resources": [
                {"title": "dbt Learn - Fundamentals", "url": "https://learn.getdbt.com/"},
                {"title": "Kimball Group Dimensional Modeling Techniques", "url": "https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/"},
            ],
            "questions": [
                {
                    "id": "da-dbt-1",
                    "prompt": "What should always be defined first when designing a fact table?",
                    "options": [
                        "Dashboard color theme",
                        "The exact grain (what one single row represents)",
                        "The PDF export font",
                        "The CEO's email address",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "da-dbt-2",
                    "prompt": "What two baseline dbt schema tests protect primary keys in almost every model?",
                    "options": [
                        "unique and not_null",
                        "lowercase and trimmed",
                        "cached and encrypted",
                        "sorted and paginated",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-dbt-3",
                    "prompt": "Why separate staging models from final mart models?",
                    "options": [
                        "Staging cleans/renames raw sources once; marts join business logic cleanly",
                        "Staging models cannot be queried by SQL",
                        "Marts bypass warehouse permissions",
                        "It increases storage cost intentionally",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "A/B Experimentation",
            "summary": "Design statistically sound online experiments, guard against peeking, and quantify lift.",
            "resources": [
                {"title": "Evan Miller - How Not To Run an A/B Test", "url": "https://www.evanmiller.org/how-not-to-run-an-ab-test.html"},
                {"title": "Trustworthy Online Controlled Experiments Summary", "url": "https://experimentguide.com/"},
            ],
            "questions": [
                {
                    "id": "da-ab-1",
                    "prompt": "Why is 'peeking' and stopping an A/B test early on the first p < 0.05 dangerous?",
                    "options": [
                        "It inflates false positive rates well above 5%",
                        "It reverses control and treatment assignments",
                        "It makes confidence intervals infinitely narrow",
                        "It breaks SQL window functions",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-ab-2",
                    "prompt": "What is a guardrail metric in an A/B experiment?",
                    "options": [
                        "A metric monitored to ensure a feature win doesn't degrade latency, crashes, or churn",
                        "The primary vanity metric on the marketing page",
                        "A random number generator seed",
                        "The sample size formula constant",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-ab-3",
                    "prompt": "What does a Sample Ratio Mismatch (SRM) indicate?",
                    "options": [
                        "A bug in randomization, logging, or bot filtering invalidating test results",
                        "The treatment group won by 100%",
                        "The dashboard chart needs a new axis",
                        "The database index is too fast",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Python",
            "summary": "Automate reproducible ETL pipelines, statistical checks, and data quality alerts in Python.",
            "resources": [
                {"title": "Python Official Tutorial", "url": "https://docs.python.org/3/tutorial/"},
            ],
            "questions": [
                {
                    "id": "da-py-1",
                    "prompt": "Why use `pathlib.Path` and context managers (`with open(...)`) in ETL scripts?",
                    "options": [
                        "Cross-platform path handling and guaranteed file descriptor cleanup on errors",
                        "It converts CSV files into Parquet automatically",
                        "It bypasses OS file permissions",
                        "It increases CPU clock frequency",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-py-2",
                    "prompt": "Why use `decimal.Decimal` or integer cents instead of `float` for financial revenue aggregations?",
                    "options": [
                        "Binary floats introduce rounding drift (e.g., 0.1 + 0.2 != 0.3) across sums",
                        "Python floats cannot represent negative numbers",
                        "Decimal disables SQL joins",
                        "Floats cannot be serialized to JSON",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-py-3",
                    "prompt": "What makes a daily analytics ingestion script idempotent?",
                    "options": [
                        "Re-running it for the same date partition produces the exact same rows without duplicates",
                        "It appends duplicate rows on every retry",
                        "It deletes the entire warehouse on failure",
                        "It uses random sleep intervals",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Pandas & Polars",
            "summary": "Transform multi-million row tables cleanly with lazy expressions, schema checks, and zero-copy ops.",
            "resources": [
                {"title": "Polars Official User Guide", "url": "https://docs.pola.rs/"},
            ],
            "questions": [
                {
                    "id": "da-pp-1",
                    "prompt": "Why does Polars `scan_parquet().filter().select().collect()` outperform eager loading?",
                    "options": [
                        "Lazy query optimization applies predicate and projection pushdown before reading data",
                        "Lazy frames skip all filtering conditions",
                        "Eager loading cannot read Parquet files",
                        "Polars uploads data to a remote server first",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-pp-2",
                    "prompt": "In Pandas, why prefer vectorized `.str` / `.loc` operations over `df.iterrows()`?",
                    "options": [
                        "`iterrows()` allocates a Python Series per row, making it orders of magnitude slower",
                        "`iterrows()` mutates column names randomly",
                        "Vectorized ops drop missing values silently",
                        "`iterrows()` only works on 2-column tables",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-pp-3",
                    "prompt": "What should you validate immediately after a many-to-one DataFrame merge?",
                    "options": [
                        "Row count and key uniqueness to catch accidental fan-out duplicates",
                        "Alphabetical order of column names",
                        "Font size of exported PNG charts",
                        "Whether index starts at 1",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "BI & Storytelling",
            "summary": "Translate ambiguous metrics into decision-ready executive narratives and clear visual hierarchies.",
            "resources": [
                {"title": "Storytelling with Data - Core Principles", "url": "https://www.storytellingwithdata.com/"},
            ],
            "questions": [
                {
                    "id": "da-bi-1",
                    "prompt": "Why pair a percentage lift (e.g., '+20% conversion') with absolute baseline volume in an executive report?",
                    "options": [
                        "Small denominators can produce huge percentage swings with negligible business impact",
                        "Executives cannot read percentage signs",
                        "Absolute numbers hide seasonality",
                        "BI tools cannot plot percentages",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "da-bi-2",
                    "prompt": "Which chart choice best communicates a monthly metric trend across 12 months?",
                    "options": [
                        "A 3D exploded pie chart",
                        "A clean line chart with direct annotations on inflection points",
                        "A scatter plot with no axis labels",
                        "A radar chart",
                    ],
                    "correct_index": 1,
                },
                {
                    "id": "da-bi-3",
                    "prompt": "What is the hallmark of an actionable stakeholder dashboard?",
                    "options": [
                        "Each KPI links directly to a clear owner, target threshold, and next decision lever",
                        "Packing 25+ unlabelled gauges onto one screen",
                        "Using 10 bright rainbow colors per bar",
                        "Updating data manually once a year",
                    ],
                    "correct_index": 0,
                },
            ],
        },
    ),
    "cybersecurity_engineer": (
        {
            "skill": "OWASP Top 10",
            "summary": "Identify and remediate injection, broken access control, SSRF, and XSS flaws.",
            "resources": [
                {"title": "OWASP Top 10 Official Project", "url": "https://owasp.org/www-project-top-ten/"},
                {"title": "PortSwigger Web Security Academy (Free Labs)", "url": "https://portswigger.net/web-security"},
            ],
            "questions": [
                {
                    "id": "sec-owasp-1",
                    "prompt": "What is the primary defense against SQL Injection?",
                    "options": [
                        "Parameterized queries / prepared statements",
                        "Base64 encoding user inputs",
                        "Hiding database table names in CSS",
                        "Using GET instead of POST",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-owasp-2",
                    "prompt": "An API `/api/orders/1042` returns another user's invoice when ID is changed. Which flaw is this?",
                    "options": [
                        "Broken Object Level Authorization (BOLA / IDOR)",
                        "Cross-Site Request Forgery",
                        "DNS Cache Poisoning",
                        "Buffer Overflow",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-owasp-3",
                    "prompt": "Why does Server-Side Request Forgery (SSRF) pose high cloud risk?",
                    "options": [
                        "Attackers can trick servers into querying internal metadata services like 169.254.169.254",
                        "It slows down CSS animations",
                        "It changes browser bookmarks",
                        "It disables HTTPS on localhost only",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Cloud IAM & Zero Trust",
            "summary": "Enforce least privilege, short-lived credentials, and network segmentation.",
            "resources": [
                {"title": "AWS IAM Best Practices", "url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html"},
                {"title": "NIST Zero Trust Architecture Overview", "url": "https://www.nist.gov/publications/zero-trust-architecture"},
            ],
            "questions": [
                {
                    "id": "sec-iam-1",
                    "prompt": "What is the principle of least privilege in IAM?",
                    "options": [
                        "Granting identities only the exact actions and resources needed for their task",
                        "Giving all developers root admin access for speed",
                        "Sharing one static API key across microservices",
                        "Disabling audit logging for read actions",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-iam-2",
                    "prompt": "Why prefer OIDC short-lived federation tokens over long-lived static IAM access keys in CI/CD?",
                    "options": [
                        "Short-lived tokens expire automatically and eliminate leaked permanent credentials",
                        "OIDC tokens bypass permissions checks",
                        "Static keys cannot authenticate to APIs",
                        "OIDC works without TLS",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-iam-3",
                    "prompt": "What core assumption defines Zero Trust architecture?",
                    "options": [
                        "Never trust implicitly based on network location; always verify identity and context",
                        "Everything inside the corporate VPN is completely safe",
                        "Firewalls eliminate the need for authentication",
                        "Only external traffic needs encryption",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "SIEM & Threat Hunting",
            "summary": "Correlate logs, write Sigma rules, and map adversary behaviors to MITRE ATT&CK.",
            "resources": [
                {"title": "MITRE ATT&CK Framework", "url": "https://attack.mitre.org/"},
                {"title": "SigmaHQ Detection Rules Repository", "url": "https://github.com/SigmaHQ/sigma"},
            ],
            "questions": [
                {
                    "id": "sec-siem-1",
                    "prompt": "Why map SIEM detection rules to MITRE ATT&CK techniques?",
                    "options": [
                        "To measure visibility gaps across adversary tactics and standardize alert triage",
                        "To encrypt disk partitions faster",
                        "To replace TLS certificates",
                        "To auto-approve pull requests",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-siem-2",
                    "prompt": "What causes alert fatigue in a Security Operations Center (SOC)?",
                    "options": [
                        "High-volume, un-tuned rules with excessive false positives and no context",
                        "Using structured JSON logging",
                        "Synchronizing server clocks with NTP",
                        "Running automated dependency updates",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-siem-3",
                    "prompt": "Why is centralized immutable log shipping critical during incident response?",
                    "options": [
                        "Compromised hosts cannot erase local evidence if logs are shipped off-host immediately",
                        "It reduces CPU clock speed",
                        "It prevents DNS resolution",
                        "It replaces backup snapshots",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Linux & Networking",
            "summary": "Diagnose TCP/DNS flows, inspect sockets, and enforce host-level Linux permissions and firewalls.",
            "resources": [
                {"title": "Linux Journey - Networking & Permissions", "url": "https://linuxjourney.com/"},
            ],
            "questions": [
                {
                    "id": "sec-lin-1",
                    "prompt": "Which command inspects active listening TCP/UDP sockets and owning processes on modern Linux?",
                    "options": [
                        "`ss -tulpn`",
                        "`chmod 777`",
                        "`cat /etc/hostname`",
                        "`df -h`",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-lin-2",
                    "prompt": "Why is setting `chmod 777` on application config files a security anti-pattern?",
                    "options": [
                        "It grants read, write, and execute permissions to every local user on the system",
                        "It disables SSH daemon startup",
                        "It encrypts the file with an empty key",
                        "It deletes the file on reboot",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-lin-3",
                    "prompt": "What happens during the TCP three-way handshake?",
                    "options": [
                        "SYN -> SYN-ACK -> ACK establishes connection sequence numbers",
                        "GET -> POST -> 200 OK",
                        "DNS -> ARP -> ICMP",
                        "TLS -> JWT -> HMAC",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Python Scripting",
            "summary": "Build safe security automation, log parsers, and scanners without command-injection flaws.",
            "resources": [
                {"title": "Python Security & Subprocess Best Practices", "url": "https://docs.python.org/3/library/subprocess.html"},
            ],
            "questions": [
                {
                    "id": "sec-py-1",
                    "prompt": "Why avoid `subprocess.run(..., shell=True)` with untrusted user input?",
                    "options": [
                        "Shell metacharacters (`;`, `|`, `$()`) allow arbitrary OS command injection",
                        "`shell=True` disables stdout capture",
                        "Python refuses to run `subprocess` on Linux",
                        "It converts strings to bytes",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-py-2",
                    "prompt": "Why use `hmac.compare_digest()` instead of `==` when verifying API signatures?",
                    "options": [
                        "Constant-time comparison prevents timing side-channel attacks",
                        "`==` cannot compare hexadecimal strings",
                        "`compare_digest` hashes the input with SHA-512",
                        "It bypasses UTF-8 decoding",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-py-3",
                    "prompt": "Why use `secrets.token_urlsafe()` instead of `random.choice()` for generating session tokens?",
                    "options": [
                        "`secrets` uses the OS CSPRNG, whereas `random` is predictable Mersenne Twister",
                        "`random` only works for floats",
                        "`secrets` stores tokens in PostgreSQL",
                        "`random` cannot generate 32-character strings",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Container Security",
            "summary": "Harden container images, drop Linux capabilities, scan SBOMs/CVEs, and isolate runtime workloads.",
            "resources": [
                {"title": "OWASP Docker Security Cheat Sheet", "url": "https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html"},
            ],
            "questions": [
                {
                    "id": "sec-con-1",
                    "prompt": "Why avoid mounting `/var/run/docker.sock` inside an untrusted application container?",
                    "options": [
                        "Access to the Docker socket grants effective root control over the host",
                        "It blocks container DNS resolution",
                        "It doubles image pull time",
                        "It disables stdout logging",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-con-2",
                    "prompt": "What benefit do distroless or minimal base images provide in AppSec?",
                    "options": [
                        "Removing shells, package managers, and unused binaries sharply shrinks CVE and post-exploitation surface",
                        "They run containers without a Linux kernel",
                        "They automatically patch application SQL injection",
                        "They store secrets inside image labels safely",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "sec-con-3",
                    "prompt": "What is the role of an SBOM (Software Bill of Materials) in container CI?",
                    "options": [
                        "Inventories every OS and language dependency so newly disclosed CVEs can be traced rapidly",
                        "Replaces TLS certificates on ingress",
                        "Compresses container layers into ZIP archives",
                        "Disables Kubernetes RBAC",
                    ],
                    "correct_index": 0,
                },
            ],
        },
    ),
    "product_devrel": (
        {
            "skill": "API & SDK Design",
            "summary": "Craft intuitive APIs, predictable errors, crisp DX, and 5-minute quickstarts.",
            "resources": [
                {"title": "Stripe API Design Patterns & Versioning", "url": "https://stripe.com/blog/api-versioning"},
                {"title": "OpenAPI Specification Guide", "url": "https://swagger.io/specification/"},
            ],
            "questions": [
                {
                    "id": "pdr-api-1",
                    "prompt": "What makes a developer API error response genuinely helpful?",
                    "options": [
                        "Clear error code, human explanation, offending field, and exact remediation hint",
                        "Returning HTTP 200 OK with an empty string",
                        "Exposing raw internal database stack traces",
                        "Returning generic 'Something went wrong' without status codes",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-api-2",
                    "prompt": "Why optimize 'Time to First Hello World' (TTFHW) in SDK onboarding?",
                    "options": [
                        "Developers evaluate tools in minutes; rapid first success drives adoption and retention",
                        "It increases the number of required config files",
                        "It hides authentication requirements permanently",
                        "It removes the need for automated tests",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-api-3",
                    "prompt": "When should an API introduce a breaking schema change?",
                    "options": [
                        "Behind explicit API versioning with deprecation notices and migration guides",
                        "Silently on Friday nights without documentation",
                        "By reusing old field names with opposite types",
                        "Every minor patch release",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Technical Writing",
            "summary": "Write scannable tutorials, architecture explainers, and reproducible code guides.",
            "resources": [
                {"title": "Google Technical Writing Courses (Free)", "url": "https://developers.google.com/tech-writing"},
                {"title": "Diataxis Documentation Framework", "url": "https://diataxis.fr/"},
            ],
            "questions": [
                {
                    "id": "pdr-tw-1",
                    "prompt": "According to the Diataxis framework, how do Tutorials differ from Reference docs?",
                    "options": [
                        "Tutorials are learning-oriented guided journeys; Reference is information-oriented lookup",
                        "Tutorials omit all code snippets",
                        "Reference docs tell personal stories",
                        "They are identical formats",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-tw-2",
                    "prompt": "What is the biggest trust-breaker in a developer tutorial?",
                    "options": [
                        "Outdated code snippets that fail to run when copy-pasted",
                        "Using short paragraphs",
                        "Including architecture diagrams",
                        "Listing prerequisites upfront",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-tw-3",
                    "prompt": "Why put expected output right below a CLI command example?",
                    "options": [
                        "Readers can immediately verify their local step succeeded before moving on",
                        "It doubles page load time",
                        "It replaces unit testing",
                        "It prevents Git commits",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Open Source Community",
            "summary": "Triage issues empathetically, nurture contributors, and build developer advocacy loops.",
            "resources": [
                {"title": "Open Source Guides by GitHub", "url": "https://opensource.guide/"},
                {"title": "DevRel Collective Community Resources", "url": "https://devrelcollective.fun/"},
            ],
            "questions": [
                {
                    "id": "pdr-oss-1",
                    "prompt": "What is the best first step when turning a recurring community question into leverage?",
                    "options": [
                        "Update the docs/FAQ or add a runnable example and link it in the thread",
                        "Close the issue without comment",
                        "Tell users to read the entire codebase",
                        "Disable GitHub Discussions",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-oss-2",
                    "prompt": "How do 'good first issue' labels help open-source repositories grow?",
                    "options": [
                        "They give newcomers scoped, welcoming entry points with clear acceptance criteria",
                        "They block maintainers from merging PRs",
                        "They automatically pay bounties",
                        "They disable CI checks",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-oss-3",
                    "prompt": "What bridges community feedback back into the engineering roadmap?",
                    "options": [
                        "Synthesizing friction patterns, frequency, and reproducible bug reports for product teams",
                        "Ignoring feature requests under 1,000 stars",
                        "Rewriting the backend weekly",
                        "Deleting old release notes",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "JavaScript / TypeScript",
            "summary": "Build ergonomic browser playgrounds, typed SDK clients, and resilient async developer tools.",
            "resources": [
                {"title": "MDN JavaScript & TypeScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
            ],
            "questions": [
                {
                    "id": "pdr-jsts-1",
                    "prompt": "Why ship `.d.ts` type declarations with an open-source JavaScript SDK?",
                    "options": [
                        "Developers get instant IDE autocomplete, inline docs, and compile-time error checks",
                        "It removes the need for a README",
                        "It bypasses browser CORS rules",
                        "It turns REST APIs into GraphQL",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-jsts-2",
                    "prompt": "Why prefer `textContent` over `innerHTML` when rendering untrusted user input in a web demo?",
                    "options": [
                        "`textContent` treats input strictly as text, preventing DOM-based XSS injection",
                        "`innerHTML` only works in Firefox",
                        "`textContent` automatically applies CSS animations",
                        "`innerHTML` strips whitespace",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-jsts-3",
                    "prompt": "What does `Promise.allSettled()` solve when calling multiple independent APIs in a playground?",
                    "options": [
                        "It returns each call's outcome without rejecting everything if one call fails",
                        "It executes requests sequentially one by one",
                        "It retries failed requests infinitely",
                        "It disables JSON parsing",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Public Speaking & Demos",
            "summary": "Deliver crisp live coding demos, developer talks, and resilient fallback narratives under pressure.",
            "resources": [
                {"title": "Speaking.io - Technical Talk Preparation", "url": "https://speaking.io/"},
            ],
            "questions": [
                {
                    "id": "pdr-spk-1",
                    "prompt": "What should you show in the first 60 seconds of a developer product demo?",
                    "options": [
                        "The concrete developer pain point and working end-state before diving into setup internals",
                        "Ten slides of company org charts",
                        "Reading `package.json` line by line",
                        "Installing Node.js from scratch",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-spk-2",
                    "prompt": "How do experienced DevRel speakers de-risk live coding on conference Wi-Fi?",
                    "options": [
                        "Prepare local mock/offline fallbacks, pre-staged git branches, and a backup screen recording",
                        "Never test the demo beforehand",
                        "Ask the audience to debug syntax live",
                        "Use 8pt terminal font",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-spk-3",
                    "prompt": "Why keep slide text minimal and code snippets large (24pt+) during technical talks?",
                    "options": [
                        "Audience members in the back can read code effortlessly while listening to your narrative",
                        "Projectors reject slides with >20 words",
                        "Small fonts disable syntax highlighting",
                        "It shortens video upload times",
                    ],
                    "correct_index": 0,
                },
            ],
        },
        {
            "skill": "Product Analytics",
            "summary": "Instrument developer onboarding funnels, Time-to-First-Call, and feature activation cohorts.",
            "resources": [
                {"title": "PostHog Product Analytics Guide", "url": "https://posthog.com/docs/product-analytics"},
            ],
            "questions": [
                {
                    "id": "pdr-pa-1",
                    "prompt": "Which metric best measures real developer onboarding success for an API product?",
                    "options": [
                        "Percentage of signups completing a successful authenticated API call within 15 minutes",
                        "Total homepage impressions",
                        "Number of Discord emojis reacted",
                        "GitHub repository file count",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-pa-2",
                    "prompt": "Why track funnel drop-off between `api_key_created` and `first_200_response`?",
                    "options": [
                        "It pinpoints whether friction lies in auth headers, SDK installation, or docs clarity",
                        "It increases API rate limits automatically",
                        "It replaces unit tests",
                        "It hides error logs from developers",
                    ],
                    "correct_index": 0,
                },
                {
                    "id": "pdr-pa-3",
                    "prompt": "Why avoid tracking raw PII (emails, API secrets) inside client-side analytics event properties?",
                    "options": [
                        "It violates privacy/compliance expectations and risks leaking credentials in telemetry logs",
                        "Analytics tools cannot store strings",
                        "It breaks CSS flexbox layouts",
                        "It disables browser cookies",
                    ],
                    "correct_index": 0,
                },
            ],
        },
    ),
}
