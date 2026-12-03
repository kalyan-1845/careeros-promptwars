"""Curated learning modules and mastery quizzes for AI/ML and Fullstack Cloud tracks."""

from typing import Any

LEARNING_MODULES_AI_CLOUD: dict[str, Any] = {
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
}
