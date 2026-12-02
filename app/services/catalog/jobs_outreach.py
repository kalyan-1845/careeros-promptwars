"""Mock interview prompts and cold outreach templates."""

from typing import Any, Final

from app.models.schemas import CareerTrackId

INTERVIEW_QUESTIONS: Final[dict[CareerTrackId, tuple[dict[str, Any], ...]]] = {
    "ai_ml_engineer": (
        {
            "question_id": "aiml-iq-1",
            "category": "Architecture",
            "prompt": "How would you prevent hallucinations and measure quality in a production RAG assistant?",
            "focus_keywords": ["chunk", "hybrid", "rerank", "citation", "faithfulness", "eval", "grounding", "latency"],
            "sample_strong_answer": "I use semantic chunking paired with hybrid BM25 + dense retrieval and a cross-encoder reranker to boost top-K precision. At generation time, I enforce strict system instructions to answer only from retrieved passages with inline citations, and run a CI evaluation suite measuring faithfulness and retrieval recall on a golden test set before every prompt or index change.",
        },
        {
            "question_id": "aiml-iq-2",
            "category": "Systems & Reliability",
            "prompt": "Your LLM API starts hitting 429 rate limits and high p95 latency during peak traffic. How do you stabilize it?",
            "focus_keywords": ["retry", "backoff", "cache", "timeout", "fallback", "route", "batch", "stream"],
            "sample_strong_answer": "I put strict request timeouts and bounded exponential backoff with jitter on upstream LLM calls, add a TTL or semantic cache for repeated queries, stream tokens to reduce perceived latency, and configure a deterministic or smaller-model fallback path so the user experience degrades gracefully instead of returning 500 errors.",
        },
        {
            "question_id": "aiml-iq-3",
            "category": "ML Fundamentals",
            "prompt": "When would you choose prompt engineering or RAG over fine-tuning a model?",
            "focus_keywords": ["fresh", "knowledge", "cost", "latency", "eval", "format", "data", "hallucination"],
            "sample_strong_answer": "I start with prompt engineering and evals as a baseline, use RAG whenever knowledge changes frequently or requires verifiable citations, and reserve fine-tuning (like LoRA) for teaching consistent domain style, structured output formats, or distilling a smaller low-latency model once we have curated high-signal training data.",
        },
    ),
    "fullstack_cloud": (
        {
            "question_id": "fsc-iq-1",
            "category": "Backend & Database",
            "prompt": "A dashboard endpoint slows down from 80ms to 4 seconds as users grow. Walk through how you diagnose and fix it.",
            "focus_keywords": ["explain", "index", "n+1", "pagination", "cache", "pool", "query", "profile"],
            "sample_strong_answer": "First I inspect logs and database query telemetry, run EXPLAIN ANALYZE on slow queries to spot sequential scans or missing composite indexes, check for N+1 ORM loops that can be replaced with joins or batch loading, add cursor pagination, and introduce short-TTL Redis caching for hot read aggregates.",
        },
        {
            "question_id": "fsc-iq-2",
            "category": "Reliability",
            "prompt": "How do you design an idempotent payment or webhook handler so retries never create duplicate records?",
            "focus_keywords": ["idempotency", "unique", "transaction", "lock", "hmac", "queue", "retry", "atomic"],
            "sample_strong_answer": "I require an idempotency key (or event ID) stored with a unique constraint in PostgreSQL, verify webhook HMAC signatures before processing, wrap state transitions in an atomic database transaction, and push heavy downstream work onto an async queue so retries return the recorded result safely.",
        },
        {
            "question_id": "fsc-iq-3",
            "category": "Cloud & DevOps",
            "prompt": "How do you ship a containerized full-stack app to production with zero downtime and minimal security risk?",
            "focus_keywords": ["multi-stage", "non-root", "health", "ci", "secret", "rollback", "env", "rate"],
            "sample_strong_answer": "I build minimal multi-stage Docker images running as a non-root user, keep all secrets in runtime environment/secret managers, gate merges with automated tests and security scans in GitHub Actions, expose readiness healthchecks for rolling deployments, and enforce rate limits and CORS/CSP headers at the edge.",
        },
    ),
    "data_analytics": (
        {
            "question_id": "da-iq-1",
            "category": "Product Sense",
            "prompt": "Daily active users dropped 12% overnight on your app. How do you investigate systematically?",
            "focus_keywords": ["telemetry", "logging", "segment", "platform", "funnel", "release", "seasonality", "cohort"],
            "sample_strong_answer": "First I verify data pipeline freshness and tracking instrumentation to rule out a logging outage. Next I slice the drop by platform (iOS/Android/Web), geography, user cohort, and recent app releases, then trace the onboarding/login funnel to pinpoint whether acquisition, activation, or an API regression caused the decline.",
        },
        {
            "question_id": "da-iq-2",
            "category": "Data Modeling & SQL",
            "prompt": "How do you deduplicate clickstream events in SQL while preserving the latest record per session?",
            "focus_keywords": ["row_number", "partition", "order", "cte", "grain", "timestamp", "unique", "test"],
            "sample_strong_answer": "I wrap a CTE using ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC) and filter to row_num = 1, ensuring deterministic tie-breaking, clear table grain, and automated dbt unique/not_null tests downstream.",
        },
        {
            "question_id": "da-iq-3",
            "category": "Experimentation",
            "prompt": "A PM wants to stop an A/B test on day 2 because conversion is up 8% with p = 0.03. What do you advise?",
            "focus_keywords": ["peek", "sample", "power", "novelty", "srm", "guardrail", "duration", "false"],
            "sample_strong_answer": "I advise against stopping early because repeated peeking inflates false positives, day-2 traffic often reflects novelty bias or weekday skew, and we must wait for the pre-computed sample size while verifying there is no Sample Ratio Mismatch or guardrail regression.",
        },
    ),
    "cybersecurity_engineer": (
        {
            "question_id": "sec-iq-1",
            "category": "AppSec",
            "prompt": "You discover an IDOR vulnerability and an SSRF vector during a pre-release API review. How do you fix both?",
            "focus_keywords": ["authorization", "owner", "allowlist", "metadata", "network", "redirect", "test", "least"],
            "sample_strong_answer": "For IDOR, I enforce server-side object ownership checks tied to the authenticated principal on every read/write query rather than trusting client IDs. For SSRF, I block private/link-local IP ranges including cloud metadata endpoints, restrict outbound requests to an explicit host allowlist, disable arbitrary redirects, and add regression tests.",
        },
        {
            "question_id": "sec-iq-2",
            "category": "Cloud Security",
            "prompt": "How would you secure a CI/CD pipeline deploying containers to the cloud?",
            "focus_keywords": ["oidc", "short-lived", "trivy", "non-root", "sbom", "secret", "signed", "least"],
            "sample_strong_answer": "I eliminate static cloud keys in favor of short-lived OIDC federation with least-privilege deploy roles, run secret scanning and Trivy vulnerability gates on pull requests, enforce branch protection, use minimal non-root images, and verify signed artifacts before cluster rollout.",
        },
        {
            "question_id": "sec-iq-3",
            "category": "Incident Response",
            "prompt": "At 2 AM an alert shows unusual outbound spikes and repeated 401/403 bursts from one microservice. What is your triage plan?",
            "focus_keywords": ["contain", "isolate", "rotate", "logs", "timeline", "iam", "ioc", "postmortem"],
            "sample_strong_answer": "I triage scope in centralized immutable logs to confirm true positive vs. scanner noise, isolate the affected container or revoke compromised IAM/API credentials immediately without destroying forensic state, trace lateral movement indicators, patch the root entry vector, and run a blameless post-mortem with new Sigma detection rules.",
        },
    ),
    "product_devrel": (
        {
            "question_id": "pdr-iq-1",
            "category": "Developer Experience",
            "prompt": "Developers sign up for your API key but 60% drop off before making their first successful request. How do you fix it?",
            "focus_keywords": ["quickstart", "ttfhw", "error", "sandbox", "copy", "funnel", "telemetry", "feedback"],
            "sample_strong_answer": "I instrument the exact drop-off step—signup, key copy, curl/SDK run, or auth error—then interview 5 developers who stalled. Next I ship an interactive zero-install browser sandbox, pre-populate API keys in copy-pasteable quickstarts, and rewrite cryptic error responses into actionable fix hints.",
        },
        {
            "question_id": "pdr-iq-2",
            "category": "Technical Advocacy",
            "prompt": "How do you measure whether a DevRel tutorial, workshop, or OSS campaign actually worked?",
            "focus_keywords": ["activation", "retention", "first", "pr", "issue", "adoption", "feedback", "product"],
            "sample_strong_answer": "Beyond vanity pageviews, I track developer activation—cloned starter repos, Time-to-First-Hello-World completion, 7-day active API keys, merged community PRs, and structured product friction insights fed back to engineering.",
        },
        {
            "question_id": "pdr-iq-3",
            "category": "Product Engineering",
            "prompt": "How do you balance writing clear documentation with shipping actual code features?",
            "focus_keywords": ["diataxis", "ci", "example", "openapi", "test", "contract", "friction", "scope"],
            "sample_strong_answer": "I treat docs as part of the shipping contract: auto-generate reference docs from OpenAPI/typed schemas, test tutorial snippets in CI so they never rot, and build reusable starter templates that both validate the SDK ergonomics and unblock external developers.",
        },
    ),
}

OUTREACH_TEMPLATES: Final[dict[CareerTrackId, dict[str, str]]] = {
    "ai_ml_engineer": {
        "cold_dm": "Hi {recruiter_or_founder}, I'm a B.Tech builder focused on Applied AI & RAG reliability. I recently shipped {project} with automated faithfulness evals and latency caching. Would love to share a 2-minute demo if your team has AI engineering intern openings!",
        "referral_note": "Hey {connection}, I noticed {company} is scaling its Applied AI stack. I've built production-style FastAPI + PyTorch/RAG services with measurable eval metrics—happy to send my 1-page resume and GitHub demo if you're open to referring.",
    },
    "fullstack_cloud": {
        "cold_dm": "Hi {recruiter_or_founder}, I build resilient TypeScript/React + FastAPI/PostgreSQL apps deployed with Docker and CI/CD. I just launched {project} and would love to be considered for Software/Full-Stack Intern roles at {company}.",
        "referral_note": "Hey {connection}, I've been following {company}'s engineering work. I recently shipped {project} with indexed Postgres queries and automated CI tests—would appreciate a quick look or referral for your SWE intern track.",
    },
    "data_analytics": {
        "cold_dm": "Hi {recruiter_or_founder}, I focus on SQL/dbt data modeling and A/B experimentation. I recently built {project} uncovering retention & funnel metrics—would love to connect regarding Data Analyst / Analytics Engineer internships.",
        "referral_note": "Hey {connection}, I saw the Analytics Intern opening at {company}. I've modeled star-schema datasets in dbt/SQL and automated Python data-quality checks—happy to share my case study link!",
    },
    "cybersecurity_engineer": {
        "cold_dm": "Hi {recruiter_or_founder}, I'm an AppSec & Cloud Security student builder focused on OWASP hardening, IAM least-privilege auditing, and automated CI security gates. Would love to share my {project} repo for security intern roles.",
        "referral_note": "Hey {connection}, I'm passionate about AppSec and detection engineering. I built {project} with automated vulnerability gates and MITRE ATT&CK log rules—would love your advice or referral at {company}.",
    },
    "product_devrel": {
        "cold_dm": "Hi {recruiter_or_founder}, I love bridging developer tools and community adoption. I built {project} with an interactive quickstart that cut setup time under 2 minutes—excited to explore Product Engineering / DevRel intern opportunities!",
        "referral_note": "Hey {connection}, I've been using {company}'s developer docs and love the product. I've shipped SDKs, technical tutorials, and OSS onboarding PRs—would love to chat about Product/DevRel intern roles.",
    },
}
