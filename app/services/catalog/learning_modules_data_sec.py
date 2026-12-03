"""Curated learning modules and mastery quizzes for Data, Security, and DevRel tracks."""

from typing import Any

LEARNING_MODULES_DATA_SEC: dict[str, Any] = {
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
                    "id": "da-sql-1", "correct_index": 0,
                    "prompt": "How do window functions (e.g., ROW_NUMBER() OVER) differ from GROUP BY?",
                    "options": ["Window functions compute values across partitions without collapsing individual rows", "Window functions delete duplicate rows automatically", "GROUP BY cannot be used with COUNT()", "Window functions only work in NoSQL databases"],
                },
                {
                    "id": "da-sql-2", "correct_index": 1,
                    "prompt": "When joining orders to users where some users have 0 orders, which join keeps all users?",
                    "options": ["INNER JOIN", "LEFT JOIN from users to orders", "CROSS JOIN", "SELF JOIN"],
                },
                {
                    "id": "da-sql-3", "correct_index": 0,
                    "prompt": "Why avoid filtering a LEFT JOIN's right-table column in the WHERE clause instead of ON?",
                    "options": ["It converts the LEFT JOIN effectively into an INNER JOIN, dropping unmatched rows", "SQL syntax forbids WHERE with LEFT JOIN", "It doubles all numeric sums", "It forces full disk formatting"],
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
                    "id": "da-dbt-1", "correct_index": 1,
                    "prompt": "What should always be defined first when designing a fact table?",
                    "options": ["Dashboard color theme", "The exact grain (what one single row represents)", "The PDF export font", "The CEO's email address"],
                },
                {
                    "id": "da-dbt-2", "correct_index": 0,
                    "prompt": "What two baseline dbt schema tests protect primary keys in almost every model?",
                    "options": ["unique and not_null", "lowercase and trimmed", "cached and encrypted", "sorted and paginated"],
                },
                {
                    "id": "da-dbt-3", "correct_index": 0,
                    "prompt": "Why separate staging models from final mart models?",
                    "options": ["Staging cleans/renames raw sources once; marts join business logic cleanly", "Staging models cannot be queried by SQL", "Marts bypass warehouse permissions", "It increases storage cost intentionally"],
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
                    "id": "da-ab-1", "correct_index": 0,
                    "prompt": "Why is 'peeking' and stopping an A/B test early on the first p < 0.05 dangerous?",
                    "options": ["It inflates false positive rates well above 5%", "It reverses control and treatment assignments", "It makes confidence intervals infinitely narrow", "It breaks SQL window functions"],
                },
                {
                    "id": "da-ab-2", "correct_index": 0,
                    "prompt": "What is a guardrail metric in an A/B experiment?",
                    "options": ["A metric monitored to ensure a feature win doesn't degrade latency, crashes, or churn", "The primary vanity metric on the marketing page", "A random number generator seed", "The sample size formula constant"],
                },
                {
                    "id": "da-ab-3", "correct_index": 0,
                    "prompt": "What does a Sample Ratio Mismatch (SRM) indicate?",
                    "options": ["A bug in randomization, logging, or bot filtering invalidating test results", "The treatment group won by 100%", "The dashboard chart needs a new axis", "The database index is too fast"],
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
                    "id": "da-py-1", "correct_index": 0,
                    "prompt": "Why use `pathlib.Path` and context managers (`with open(...)`) in ETL scripts?",
                    "options": ["Cross-platform path handling and guaranteed file descriptor cleanup on errors", "It converts CSV files into Parquet automatically", "It bypasses OS file permissions", "It increases CPU clock frequency"],
                },
                {
                    "id": "da-py-2", "correct_index": 0,
                    "prompt": "Why use `decimal.Decimal` or integer cents instead of `float` for financial revenue aggregations?",
                    "options": ["Binary floats introduce rounding drift (e.g., 0.1 + 0.2 != 0.3) across sums", "Python floats cannot represent negative numbers", "Decimal disables SQL joins", "Floats cannot be serialized to JSON"],
                },
                {
                    "id": "da-py-3", "correct_index": 0,
                    "prompt": "What makes a daily analytics ingestion script idempotent?",
                    "options": ["Re-running it for the same date partition produces the exact same rows without duplicates", "It appends duplicate rows on every retry", "It deletes the entire warehouse on failure", "It uses random sleep intervals"],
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
                    "id": "da-pp-1", "correct_index": 0,
                    "prompt": "Why does Polars `scan_parquet().filter().select().collect()` outperform eager loading?",
                    "options": ["Lazy query optimization applies predicate and projection pushdown before reading data", "Lazy frames skip all filtering conditions", "Eager loading cannot read Parquet files", "Polars uploads data to a remote server first"],
                },
                {
                    "id": "da-pp-2", "correct_index": 0,
                    "prompt": "In Pandas, why prefer vectorized `.str` / `.loc` operations over `df.iterrows()`?",
                    "options": ["`iterrows()` allocates a Python Series per row, making it orders of magnitude slower", "`iterrows()` mutates column names randomly", "Vectorized ops drop missing values silently", "`iterrows()` only works on 2-column tables"],
                },
                {
                    "id": "da-pp-3", "correct_index": 0,
                    "prompt": "What should you validate immediately after a many-to-one DataFrame merge?",
                    "options": ["Row count and key uniqueness to catch accidental fan-out duplicates", "Alphabetical order of column names", "Font size of exported PNG charts", "Whether index starts at 1"],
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
                    "id": "da-bi-1", "correct_index": 0,
                    "prompt": "Why pair a percentage lift (e.g., '+20% conversion') with absolute baseline volume in an executive report?",
                    "options": ["Small denominators can produce huge percentage swings with negligible business impact", "Executives cannot read percentage signs", "Absolute numbers hide seasonality", "BI tools cannot plot percentages"],
                },
                {
                    "id": "da-bi-2", "correct_index": 1,
                    "prompt": "Which chart choice best communicates a monthly metric trend across 12 months?",
                    "options": ["A 3D exploded pie chart", "A clean line chart with direct annotations on inflection points", "A scatter plot with no axis labels", "A radar chart"],
                },
                {
                    "id": "da-bi-3", "correct_index": 0,
                    "prompt": "What is the hallmark of an actionable stakeholder dashboard?",
                    "options": ["Each KPI links directly to a clear owner, target threshold, and next decision lever", "Packing 25+ unlabelled gauges onto one screen", "Using 10 bright rainbow colors per bar", "Updating data manually once a year"],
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
                    "id": "sec-owasp-1", "correct_index": 0,
                    "prompt": "What is the primary defense against SQL Injection?",
                    "options": ["Parameterized queries / prepared statements", "Base64 encoding user inputs", "Hiding database table names in CSS", "Using GET instead of POST"],
                },
                {
                    "id": "sec-owasp-2", "correct_index": 0,
                    "prompt": "An API `/api/orders/1042` returns another user's invoice when ID is changed. Which flaw is this?",
                    "options": ["Broken Object Level Authorization (BOLA / IDOR)", "Cross-Site Request Forgery", "DNS Cache Poisoning", "Buffer Overflow"],
                },
                {
                    "id": "sec-owasp-3", "correct_index": 0,
                    "prompt": "Why does Server-Side Request Forgery (SSRF) pose high cloud risk?",
                    "options": ["Attackers can trick servers into querying internal metadata services like 169.254.169.254", "It slows down CSS animations", "It changes browser bookmarks", "It disables HTTPS on localhost only"],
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
                    "id": "sec-iam-1", "correct_index": 0,
                    "prompt": "What is the principle of least privilege in IAM?",
                    "options": ["Granting identities only the exact actions and resources needed for their task", "Giving all developers root admin access for speed", "Sharing one static API key across microservices", "Disabling audit logging for read actions"],
                },
                {
                    "id": "sec-iam-2", "correct_index": 0,
                    "prompt": "Why prefer OIDC short-lived federation tokens over long-lived static IAM access keys in CI/CD?",
                    "options": ["Short-lived tokens expire automatically and eliminate leaked permanent credentials", "OIDC tokens bypass permissions checks", "Static keys cannot authenticate to APIs", "OIDC works without TLS"],
                },
                {
                    "id": "sec-iam-3", "correct_index": 0,
                    "prompt": "What core assumption defines Zero Trust architecture?",
                    "options": ["Never trust implicitly based on network location; always verify identity and context", "Everything inside the corporate VPN is completely safe", "Firewalls eliminate the need for authentication", "Only external traffic needs encryption"],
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
                    "id": "sec-siem-1", "correct_index": 0,
                    "prompt": "Why map SIEM detection rules to MITRE ATT&CK techniques?",
                    "options": ["To measure visibility gaps across adversary tactics and standardize alert triage", "To encrypt disk partitions faster", "To replace TLS certificates", "To auto-approve pull requests"],
                },
                {
                    "id": "sec-siem-2", "correct_index": 0,
                    "prompt": "What causes alert fatigue in a Security Operations Center (SOC)?",
                    "options": ["High-volume, un-tuned rules with excessive false positives and no context", "Using structured JSON logging", "Synchronizing server clocks with NTP", "Running automated dependency updates"],
                },
                {
                    "id": "sec-siem-3", "correct_index": 0,
                    "prompt": "Why is centralized immutable log shipping critical during incident response?",
                    "options": ["Compromised hosts cannot erase local evidence if logs are shipped off-host immediately", "It reduces CPU clock speed", "It prevents DNS resolution", "It replaces backup snapshots"],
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
                    "id": "sec-lin-1", "correct_index": 0,
                    "prompt": "Which command inspects active listening TCP/UDP sockets and owning processes on modern Linux?",
                    "options": ["`ss -tulpn`", "`chmod 777`", "`cat /etc/hostname`", "`df -h`"],
                },
                {
                    "id": "sec-lin-2", "correct_index": 0,
                    "prompt": "Why is setting `chmod 777` on application config files a security anti-pattern?",
                    "options": ["It grants read, write, and execute permissions to every local user on the system", "It disables SSH daemon startup", "It encrypts the file with an empty key", "It deletes the file on reboot"],
                },
                {
                    "id": "sec-lin-3", "correct_index": 0,
                    "prompt": "What happens during the TCP three-way handshake?",
                    "options": ["SYN -> SYN-ACK -> ACK establishes connection sequence numbers", "GET -> POST -> 200 OK", "DNS -> ARP -> ICMP", "TLS -> JWT -> HMAC"],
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
                    "id": "sec-py-1", "correct_index": 0,
                    "prompt": "Why avoid `subprocess.run(..., shell=True)` with untrusted user input?",
                    "options": ["Shell metacharacters (`;`, `|`, `$()`) allow arbitrary OS command injection", "`shell=True` disables stdout capture", "Python refuses to run `subprocess` on Linux", "It converts strings to bytes"],
                },
                {
                    "id": "sec-py-2", "correct_index": 0,
                    "prompt": "Why use `hmac.compare_digest()` instead of `==` when verifying API signatures?",
                    "options": ["Constant-time comparison prevents timing side-channel attacks", "`==` cannot compare hexadecimal strings", "`compare_digest` hashes the input with SHA-512", "It bypasses UTF-8 decoding"],
                },
                {
                    "id": "sec-py-3", "correct_index": 0,
                    "prompt": "Why use `secrets.token_urlsafe()` instead of `random.choice()` for generating session tokens?",
                    "options": ["`secrets` uses the OS CSPRNG, whereas `random` is predictable Mersenne Twister", "`random` only works for floats", "`secrets` stores tokens in PostgreSQL", "`random` cannot generate 32-character strings"],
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
                    "id": "sec-con-1", "correct_index": 0,
                    "prompt": "Why avoid mounting `/var/run/docker.sock` inside an untrusted application container?",
                    "options": ["Access to the Docker socket grants effective root control over the host", "It blocks container DNS resolution", "It doubles image pull time", "It disables stdout logging"],
                },
                {
                    "id": "sec-con-2", "correct_index": 0,
                    "prompt": "What benefit do distroless or minimal base images provide in AppSec?",
                    "options": ["Removing shells, package managers, and unused binaries sharply shrinks CVE and post-exploitation surface", "They run containers without a Linux kernel", "They automatically patch application SQL injection", "They store secrets inside image labels safely"],
                },
                {
                    "id": "sec-con-3", "correct_index": 0,
                    "prompt": "What is the role of an SBOM (Software Bill of Materials) in container CI?",
                    "options": ["Inventories every OS and language dependency so newly disclosed CVEs can be traced rapidly", "Replaces TLS certificates on ingress", "Compresses container layers into ZIP archives", "Disables Kubernetes RBAC"],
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
                    "id": "pdr-api-1", "correct_index": 0,
                    "prompt": "What makes a developer API error response genuinely helpful?",
                    "options": ["Clear error code, human explanation, offending field, and exact remediation hint", "Returning HTTP 200 OK with an empty string", "Exposing raw internal database stack traces", "Returning generic 'Something went wrong' without status codes"],
                },
                {
                    "id": "pdr-api-2", "correct_index": 0,
                    "prompt": "Why optimize 'Time to First Hello World' (TTFHW) in SDK onboarding?",
                    "options": ["Developers evaluate tools in minutes; rapid first success drives adoption and retention", "It increases the number of required config files", "It hides authentication requirements permanently", "It removes the need for automated tests"],
                },
                {
                    "id": "pdr-api-3", "correct_index": 0,
                    "prompt": "When should an API introduce a breaking schema change?",
                    "options": ["Behind explicit API versioning with deprecation notices and migration guides", "Silently on Friday nights without documentation", "By reusing old field names with opposite types", "Every minor patch release"],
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
                    "id": "pdr-tw-1", "correct_index": 0,
                    "prompt": "According to the Diataxis framework, how do Tutorials differ from Reference docs?",
                    "options": ["Tutorials are learning-oriented guided journeys; Reference is information-oriented lookup", "Tutorials omit all code snippets", "Reference docs tell personal stories", "They are identical formats"],
                },
                {
                    "id": "pdr-tw-2", "correct_index": 0,
                    "prompt": "What is the biggest trust-breaker in a developer tutorial?",
                    "options": ["Outdated code snippets that fail to run when copy-pasted", "Using short paragraphs", "Including architecture diagrams", "Listing prerequisites upfront"],
                },
                {
                    "id": "pdr-tw-3", "correct_index": 0,
                    "prompt": "Why put expected output right below a CLI command example?",
                    "options": ["Readers can immediately verify their local step succeeded before moving on", "It doubles page load time", "It replaces unit testing", "It prevents Git commits"],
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
                    "id": "pdr-oss-1", "correct_index": 0,
                    "prompt": "What is the best first step when turning a recurring community question into leverage?",
                    "options": ["Update the docs/FAQ or add a runnable example and link it in the thread", "Close the issue without comment", "Tell users to read the entire codebase", "Disable GitHub Discussions"],
                },
                {
                    "id": "pdr-oss-2", "correct_index": 0,
                    "prompt": "How do 'good first issue' labels help open-source repositories grow?",
                    "options": ["They give newcomers scoped, welcoming entry points with clear acceptance criteria", "They block maintainers from merging PRs", "They automatically pay bounties", "They disable CI checks"],
                },
                {
                    "id": "pdr-oss-3", "correct_index": 0,
                    "prompt": "What bridges community feedback back into the engineering roadmap?",
                    "options": ["Synthesizing friction patterns, frequency, and reproducible bug reports for product teams", "Ignoring feature requests under 1,000 stars", "Rewriting the backend weekly", "Deleting old release notes"],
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
                    "id": "pdr-jsts-1", "correct_index": 0,
                    "prompt": "Why ship `.d.ts` type declarations with an open-source JavaScript SDK?",
                    "options": ["Developers get instant IDE autocomplete, inline docs, and compile-time error checks", "It removes the need for a README", "It bypasses browser CORS rules", "It turns REST APIs into GraphQL"],
                },
                {
                    "id": "pdr-jsts-2", "correct_index": 0,
                    "prompt": "Why prefer `textContent` over `innerHTML` when rendering untrusted user input in a web demo?",
                    "options": ["`textContent` treats input strictly as text, preventing DOM-based XSS injection", "`innerHTML` only works in Firefox", "`textContent` automatically applies CSS animations", "`innerHTML` strips whitespace"],
                },
                {
                    "id": "pdr-jsts-3", "correct_index": 0,
                    "prompt": "What does `Promise.allSettled()` solve when calling multiple independent APIs in a playground?",
                    "options": ["It returns each call's outcome without rejecting everything if one call fails", "It executes requests sequentially one by one", "It retries failed requests infinitely", "It disables JSON parsing"],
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
                    "id": "pdr-spk-1", "correct_index": 0,
                    "prompt": "What should you show in the first 60 seconds of a developer product demo?",
                    "options": ["The concrete developer pain point and working end-state before diving into setup internals", "Ten slides of company org charts", "Reading `package.json` line by line", "Installing Node.js from scratch"],
                },
                {
                    "id": "pdr-spk-2", "correct_index": 0,
                    "prompt": "How do experienced DevRel speakers de-risk live coding on conference Wi-Fi?",
                    "options": ["Prepare local mock/offline fallbacks, pre-staged git branches, and a backup screen recording", "Never test the demo beforehand", "Ask the audience to debug syntax live", "Use 8pt terminal font"],
                },
                {
                    "id": "pdr-spk-3", "correct_index": 0,
                    "prompt": "Why keep slide text minimal and code snippets large (24pt+) during technical talks?",
                    "options": ["Audience members in the back can read code effortlessly while listening to your narrative", "Projectors reject slides with >20 words", "Small fonts disable syntax highlighting", "It shortens video upload times"],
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
                    "id": "pdr-pa-1", "correct_index": 0,
                    "prompt": "Which metric best measures real developer onboarding success for an API product?",
                    "options": ["Percentage of signups completing a successful authenticated API call within 15 minutes", "Total homepage impressions", "Number of Discord emojis reacted", "GitHub repository file count"],
                },
                {
                    "id": "pdr-pa-2", "correct_index": 0,
                    "prompt": "Why track funnel drop-off between `api_key_created` and `first_200_response`?",
                    "options": ["It pinpoints whether friction lies in auth headers, SDK installation, or docs clarity", "It increases API rate limits automatically", "It replaces unit tests", "It hides error logs from developers"],
                },
                {
                    "id": "pdr-pa-3", "correct_index": 0,
                    "prompt": "Why avoid tracking raw PII (emails, API secrets) inside client-side analytics event properties?",
                    "options": ["It violates privacy/compliance expectations and risks leaking credentials in telemetry logs", "Analytics tools cannot store strings", "It breaks CSS flexbox layouts", "It disables browser cookies"],
                },
            ],
        },
    ),
}
