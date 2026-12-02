/* ==========================================================================
   CareerOS Frontend Application — Safe DOM Construction & Connected State
   ========================================================================== */
"use strict";

(() => {
  const STORAGE_KEY = "careeros_state_v1";
  const FETCH_TIMEOUT_MS = 15000;
  const MAX_AGENT_MESSAGES = 40;

  const TRACK_TASK_PREFIXES = {
    ai_ml_engineer: ["aiml-"],
    fullstack_cloud: ["fsc-", "fs-"],
    data_analytics: ["da-"],
    cybersecurity_engineer: ["sec-"],
    product_devrel: ["pdr-", "devrel-"],
  };

  const TAB_ORDER = [
    "discover",
    "roadmap",
    "learn",
    "projects",
    "opportunities",
    "identity",
    "jobs",
    "agent",
  ];

  const DEFAULT_TRACK_META = {
    ai_ml_engineer: {
      title: "AI & ML Systems Engineer",
      tagline: "Build RAG pipelines, fine-tuned models, and production inference APIs",
      core_skills: ["Python", "PyTorch", "RAG & Vector DBs", "FastAPI", "LLM Evaluation", "Docker"],
    },
    fullstack_cloud: {
      title: "Full-Stack & Cloud Engineer",
      tagline: "Ship scalable web apps, APIs, and cloud-native deployments",
      core_skills: ["TypeScript", "React", "Node.js / FastAPI", "PostgreSQL", "Docker", "AWS / Cloud CI/CD"],
    },
    data_analytics: {
      title: "Data & Analytics Engineer",
      tagline: "Turn messy datasets into SQL pipelines, BI dashboards, and insights",
      core_skills: ["SQL", "Python", "dbt / Data Modeling", "Pandas & Polars", "BI & Storytelling", "A/B Experimentation"],
    },
    cybersecurity_engineer: {
      title: "Cybersecurity & AppSec Engineer",
      tagline: "Secure applications, networks, and cloud infrastructure proactively",
      core_skills: ["Linux & Networking", "OWASP Top 10", "Python Scripting", "Cloud IAM & Zero Trust", "SIEM & Threat Hunting", "Container Security"],
    },
    product_devrel: {
      title: "Product Engineer & DevRel",
      tagline: "Bridge developer tools, technical storytelling, and rapid product shipping",
      core_skills: ["JavaScript / TypeScript", "API & SDK Design", "Technical Writing", "Public Speaking & Demos", "Open Source Community", "Product Analytics"],
    },
  };

  const SUGGESTED_INTERESTS = [
    "Generative AI",
    "Backend APIs",
    "Web Apps",
    "Cloud & DevOps",
    "Data Science",
    "Cybersecurity",
    "Open Source",
    "Developer Tools",
  ];

  const SUGGESTED_SKILLS = [
    "Python",
    "JavaScript",
    "FastAPI",
    "React",
    "SQL",
    "Git",
    "Docker",
    "Linux",
    "PyTorch",
    "TypeScript",
  ];

  const PERSONAS = {
    confused_2nd_year: {
      label: "Confused 2nd Year",
      studentName: "Aarav Sharma",
      yearOfStudy: "2nd Year B.Tech",
      weeklyHours: 10,
      goalTimelineWeeks: 16,
      interests: ["Generative AI", "Web Apps", "Open Source"],
      currentSkills: ["Python", "HTML", "CSS", "Git"],
      confusionNote:
        "I see AI, web dev, and cybersecurity everywhere. I know basic Python and HTML, and feel overwhelmed on what to focus on for internships.",
      activeTrackId: "ai_ml_engineer",
      completedTaskIds: [],
      verifiedSkills: [],
      shippedProjects: [],
      resumeBullets: [
        "Built a CLI Python study tracker using JSON persistence for semester coursework.",
      ],
      opportunityStatuses: {},
    },
    ai_builder: {
      label: "AI Builder Aiming for Internships",
      studentName: "Diya Nair",
      yearOfStudy: "3rd Year B.Tech",
      weeklyHours: 16,
      goalTimelineWeeks: 12,
      interests: ["Generative AI", "Backend APIs", "Developer Tools"],
      currentSkills: ["Python", "FastAPI", "SQL", "Git", "Prompt Engineering"],
      confusionNote:
        "I have built small LLM wrappers, now I want a structured path to land an AI/ML engineering internship with production projects.",
      activeTrackId: "ai_ml_engineer",
      completedTaskIds: [],
      verifiedSkills: [],
      shippedProjects: [],
      resumeBullets: [
        "Developed a FastAPI document Q&A prototype using vector search for 200+ PDF notes.",
      ],
      opportunityStatuses: {},
    },
    fullstack_final: {
      label: "Full-Stack Final Year",
      studentName: "Rohan Verma",
      yearOfStudy: "4th Year B.Tech",
      weeklyHours: 20,
      goalTimelineWeeks: 8,
      interests: ["Web Apps", "Cloud & DevOps", "Backend APIs"],
      currentSkills: ["JavaScript", "React", "Node.js", "PostgreSQL", "Docker", "Git"],
      confusionNote:
        "Final year placements are here. I need to polish my ATS resume, close cloud deployment gaps, and ace technical interviews.",
      activeTrackId: "fullstack_cloud",
      completedTaskIds: [],
      verifiedSkills: [],
      shippedProjects: [],
      resumeBullets: [
        "Engineered a React + Node.js campus event platform serving 600+ active students.",
        "Containerized backend services with Docker Compose to cut local onboarding time by 50%.",
      ],
      opportunityStatuses: {},
    },
  };

  function createDefaultState() {
    return {
      activeTab: "discover",
      activePersona: null,
      studentName: "Student Builder",
      yearOfStudy: "3rd Year B.Tech",
      weeklyHours: 12,
      goalTimelineWeeks: 12,
      interests: ["Generative AI", "Backend APIs"],
      currentSkills: ["Python", "Git", "SQL"],
      confusionNote:
        "I enjoy building apps with Python and want clarity on which track gives me the strongest internship odds in 12 weeks.",
      activeTrackId: "ai_ml_engineer",
      discovered: false,
      discoverResponse: null,
      roadmapData: null,
      completedTaskIds: [],
      learnModules: [],
      selectedQuizSkill: null,
      verifiedSkills: [],
      githubProvenSkills: [],
      evidenceTokens: [],
      projectsData: [],
      shippedProjects: [], // [{project_id, title, tech_stack, resume_bullet}]
      opportunitiesData: [],
      opportunityFilter: "All",
      opportunityStatuses: {}, // { [oppId]: "Saved" | "Applied" | "Interviewing" }
      resumeBullets: [
        "Built a Python automation tool to organize class notes and deadlines.",
      ],
      atsResult: null,
      jobsData: { questions: [], outreach_templates: [] },
      selectedQuestionId: null,
      practicedQuestions: [],
      schemaVersion: 2,
      agentActionHistory: [],
      agentMessages: [
        {
          role: "agent",
          text: "Welcome to CareerOS! I track your active career track, verified skills, roadmap milestones, shipped projects, and saved opportunities. Ask me what to prioritize next.",
          mode: "deterministic_fallback",
          readiness_score: 0,
          suggested_actions: [
            {
              action_type: "navigate_tab",
              label: "Run Track Discovery",
              payload: "discover",
            },
            {
              action_type: "navigate_tab",
              label: "Inspect 4-Phase Roadmap",
              payload: "roadmap",
            },
          ],
        },
      ],
    };
  }

  let state = loadState();
  let trackCatalog = { ...DEFAULT_TRACK_META };

  // ========================================================================
  // Persistence & Helpers
  // ========================================================================
  function loadState() {
    const base = createDefaultState();
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return base;
      const parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== "object") return base;
      const safeTrack =
        parsed.activeTrackId && DEFAULT_TRACK_META[parsed.activeTrackId]
          ? parsed.activeTrackId
          : base.activeTrackId;
      const safeHours = Number(parsed.weeklyHours);
      const safeTimeline = Number(parsed.goalTimelineWeeks);
      return {
        ...base,
        ...parsed,
        schemaVersion: 2,
        activeTrackId: safeTrack,
        weeklyHours: Number.isFinite(safeHours) ? Math.min(60, Math.max(2, Math.round(safeHours))) : base.weeklyHours,
        goalTimelineWeeks: Number.isFinite(safeTimeline) ? Math.min(52, Math.max(4, Math.round(safeTimeline))) : base.goalTimelineWeeks,
        interests: Array.isArray(parsed.interests) ? uniqueCaseInsensitive(parsed.interests) : base.interests,
        currentSkills: Array.isArray(parsed.currentSkills) ? uniqueCaseInsensitive(parsed.currentSkills) : base.currentSkills,
        completedTaskIds: Array.isArray(parsed.completedTaskIds) ? uniqueCaseInsensitive(parsed.completedTaskIds) : [],
        verifiedSkills: Array.isArray(parsed.verifiedSkills) ? uniqueCaseInsensitive(parsed.verifiedSkills) : [],
        githubProvenSkills: Array.isArray(parsed.githubProvenSkills) ? uniqueCaseInsensitive(parsed.githubProvenSkills) : [],
        evidenceTokens: Array.isArray(parsed.evidenceTokens) ? parsed.evidenceTokens.filter((t) => typeof t === "string") : [],
        shippedProjects: Array.isArray(parsed.shippedProjects) ? parsed.shippedProjects : [],
        resumeBullets: Array.isArray(parsed.resumeBullets) ? parsed.resumeBullets : base.resumeBullets,
        practicedQuestions: Array.isArray(parsed.practicedQuestions) ? parsed.practicedQuestions : [],
        agentActionHistory: Array.isArray(parsed.agentActionHistory) ? parsed.agentActionHistory : [],
        agentMessages:
          Array.isArray(parsed.agentMessages) && parsed.agentMessages.length > 0
            ? parsed.agentMessages.slice(-MAX_AGENT_MESSAGES)
            : base.agentMessages,
        opportunityStatuses:
          parsed.opportunityStatuses && typeof parsed.opportunityStatuses === "object"
            ? parsed.opportunityStatuses
            : {},
      };
    } catch {
      try {
        localStorage.removeItem(STORAGE_KEY);
      } catch {
        // Ignore storage cleanup errors
      }
      return base;
    }
  }

  function saveState() {
    try {
      if (Array.isArray(state.agentMessages) && state.agentMessages.length > MAX_AGENT_MESSAGES) {
        state.agentMessages = state.agentMessages.slice(-MAX_AGENT_MESSAGES);
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors gracefully
    }
  }

  function getSavedOpportunityIds() {
    return Object.entries(state.opportunityStatuses || {})
      .filter(([, status]) => status && status !== "Not Tracked")
      .map(([id]) => id);
  }

  function uniqueCaseInsensitive(items) {
    const seen = new Set();
    const out = [];
    for (const raw of items) {
      const cleaned = String(raw || "").trim();
      if (!cleaned) continue;
      const key = cleaned.toLowerCase();
      if (!seen.has(key)) {
        seen.add(key);
        out.push(cleaned);
      }
    }
    return out;
  }

  function parseCsvList(raw) {
    return uniqueCaseInsensitive(String(raw || "").split(","));
  }

  const SHORT_SKILL_SYMBOLS = new Set(["c", "r"]);

  function normalizeSkill(text) {
    return String(text || "").trim().toLowerCase().replace(/\s+/g, " ");
  }

  function escapeRegExp(text) {
    return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function isMatchablePart(part) {
    return part.length >= 2 || SHORT_SKILL_SYMBOLS.has(part);
  }

  function tokenMatchesBoundary(haystack, needle) {
    const h = normalizeSkill(haystack);
    const n = normalizeSkill(needle);
    if (!h || !n) return false;
    if (h === n) return true;
    const pattern = new RegExp(`(^|[^a-z0-9])${escapeRegExp(n)}($|[^a-z0-9])`);
    return pattern.test(h);
  }

  function skillMatches(userSkill, targetSkill) {
    const u = normalizeSkill(userSkill);
    const t = normalizeSkill(targetSkill);
    if (!u || !t) return false;
    if (u === t) return true;
    const parts = t.split(/[/&]/).map((p) => normalizeSkill(p)).filter(Boolean);
    return parts.some((part) => {
      if (u === part) return true;
      if (isMatchablePart(part) && tokenMatchesBoundary(u, part)) return true;
      return isMatchablePart(u) && isMatchablePart(part) && tokenMatchesBoundary(part, u);
    });
  }

  function hasSkill(list, target) {
    const t = normalizeSkill(target);
    return (list || []).some((item) => normalizeSkill(item) === t);
  }

  function addSkillToState(skillName) {
    const cleaned = String(skillName || "").trim();
    if (!cleaned || normalizeSkill(cleaned) === "multi-stack") return false;
    if (!hasSkill(state.currentSkills, cleaned)) {
      state.currentSkills = [...state.currentSkills, cleaned];
      return true;
    }
    return false;
  }

  function getTrackTitle(trackId) {
    return (
      (trackCatalog[trackId] && trackCatalog[trackId].title) ||
      (DEFAULT_TRACK_META[trackId] && DEFAULT_TRACK_META[trackId].title) ||
      trackId
    );
  }

  function isSafeHttpUrl(rawUrl) {
    try {
      const parsed = new URL(String(rawUrl || ""), window.location.origin);
      return parsed.protocol === "https:" || parsed.protocol === "http:";
    } catch {
      return false;
    }
  }

  function escapeHtml(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function announce(message) {
    const sr = document.getElementById("status-announcer");
    if (sr) sr.textContent = message;
  }

  function showToast(message) {
    announce(message);
    const container = document.getElementById("toast-container");
    if (!container) return;
    const toast = el("div", "toast", message);
    container.appendChild(toast);
    window.setTimeout(() => {
      if (toast.parentNode) toast.parentNode.removeChild(toast);
    }, 3600);
  }

  function showError(message) {
    const banner = document.getElementById("global-error-banner");
    const text = document.getElementById("global-error-text");
    if (!banner || !text) return;
    text.textContent = message;
    banner.hidden = false;
  }

  function clearError() {
    const banner = document.getElementById("global-error-banner");
    if (banner) banner.hidden = true;
  }

  function setLoading(id, isLoading) {
    const node = document.getElementById(id);
    if (!node) return;
    node.hidden = !isLoading;
    node.setAttribute("aria-busy", isLoading ? "true" : "false");
  }

  async function apiFetch(url, options = {}) {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
    try {
      const config = {
        method: options.method || "GET",
        headers: {
          Accept: "application/json",
          ...(options.body ? { "Content-Type": "application/json" } : {}),
        },
        signal: controller.signal,
      };
      if (options.body) {
        config.body = JSON.stringify(options.body);
      }
      const res = await fetch(url, config);
      let data = null;
      const contentType = res.headers.get("content-type") || "";
      if (contentType.includes("application/json")) {
        data = await res.json();
      } else {
        const text = await res.text();
        data = { message: text };
      }
      if (!res.ok) {
        const detail =
          (data && (data.detail || data.message || data.error)) ||
          `Request failed (${res.status})`;
        const msg = typeof detail === "string" ? detail : JSON.stringify(detail);
        throw new Error(msg);
      }
      clearError();
      return data;
    } catch (err) {
      if (err && err.name === "AbortError") {
        throw new Error("Request timed out. Please retry.");
      }
      throw err;
    } finally {
      window.clearTimeout(timer);
    }
  }

  // ========================================================================
  // Readiness Computation & Global UI Sync
  // ========================================================================
  function getActiveTrackCompletedTaskIds() {
    const completed = state.completedTaskIds || [];
    const roadmap = state.roadmapData;
    if (
      roadmap &&
      roadmap.track_id === state.activeTrackId &&
      Array.isArray(roadmap.tasks) &&
      roadmap.tasks.length > 0
    ) {
      const validIds = new Set(roadmap.tasks.map((t) => t.task_id));
      return completed.filter((id) => validIds.has(id));
    }
    const prefixes = TRACK_TASK_PREFIXES[state.activeTrackId] || [];
    if (prefixes.length === 0) return completed;
    return completed.filter((id) =>
      prefixes.some((prefix) => String(id).startsWith(prefix))
    );
  }

  function countCoreOverlap(userItems, targetItems) {
    const normUser = (userItems || []).map((s) => normalizeSkill(s)).filter(Boolean);
    let hits = 0;
    (targetItems || []).forEach((target) => {
      const isHit = normUser.some((u) => skillMatches(u, target));
      if (isHit) hits += 1;
    });
    return hits;
  }

  function roundHalfUp(numerator, denominator, weight) {
    if (denominator <= 0 || numerator <= 0) return 0;
    return Math.min(weight, Math.floor((numerator / denominator) * weight + 0.5));
  }

  function computeReadinessBreakdown() {
    const meta = trackCatalog[state.activeTrackId] || DEFAULT_TRACK_META.ai_ml_engineer;
    const coreSkills = Array.isArray(meta.core_skills) ? meta.core_skills : [];
    const denom = Math.max(1, coreSkills.length);
    const activeTasks = getActiveTrackCompletedTaskIds();

    const selfHits = countCoreOverlap(state.currentSkills, coreSkills);
    const quizHits = countCoreOverlap(state.verifiedSkills, coreSkills);
    const gitHits = countCoreOverlap(state.githubProvenSkills, coreSkills);

    const selfScore = roundHalfUp(selfHits, denom, 15);
    const quizScore = roundHalfUp(quizHits, denom, 25);
    const taskScore = roundHalfUp(Math.min(8, activeTasks.length), 8, 25);
    const uniqueProjects = new Set(
      (state.shippedProjects || [])
        .map((p) => String((p && p.title) || "").trim().toLowerCase())
        .filter(Boolean)
    );
    const projectScore = Math.min(35, uniqueProjects.size * 12 + Math.min(11, gitHits * 4));

    const total = Math.max(0, Math.min(100, selfScore + quizScore + taskScore + projectScore));

    let tier = "Exploring Foundations";
    if (total >= 80) tier = "Internship & Placement Ready";
    else if (total >= 55) tier = "Strong Momentum Builder";
    else if (total >= 30) tier = "Active Track Execution";

    return {
      total,
      tier,
      segments: [
        { label: "Self-Reported Skills (Awareness)", value: selfScore, max: 15 },
        { label: "Quiz-Verified Mastery", value: quizScore, max: 25 },
        { label: "Practical Roadmap Milestones", value: taskScore, max: 25 },
        { label: "Project & GitHub Proof-of-Work", value: projectScore, max: 35 },
      ],
      assumptions: [
        "Self-reported skills cap at 15/100; listing a skill never auto-completes practical milestones.",
        "Quiz checks verify concept mastery (up to 25/100); roadmap deliverables add up to 25/100.",
        "Shipped capstones and verified GitHub repositories carry the highest weight (up to 35/100).",
      ],
    };
  }

  function updateAllSyncedViews() {
    const breakdown = computeReadinessBreakdown();
    const pct = breakdown.total;

    // Header identity & telemetry
    document.getElementById("header-student-name").textContent =
      state.studentName || "Student Builder";
    document.getElementById("header-student-year").textContent =
      state.yearOfStudy || "3rd Year B.Tech";
    document.getElementById("header-active-track").textContent = getTrackTitle(
      state.activeTrackId
    );

    const ring = document.getElementById("header-readiness-ring");
    const circumference = 138.23;
    if (ring) {
      ring.style.strokeDashoffset = String(circumference - (pct / 100) * circumference);
      ring.style.stroke =
        pct >= 75 ? "#10B981" : pct >= 45 ? "#38BDF8" : "#818CF8";
    }
    document.getElementById("header-readiness-pct").textContent = `${pct}%`;

    const bar = document.getElementById("header-readiness-bar");
    if (bar) bar.style.width = `${pct}%`;

    const pb = document.getElementById("header-readiness-progressbar");
    if (pb) pb.setAttribute("aria-valuenow", String(pct));

    document.getElementById("header-readiness-tier").textContent = breakdown.tier;
    document.getElementById("header-skills-verified").textContent = String(
      state.verifiedSkills.length
    );
    document.getElementById("header-skills-total").textContent = `${state.currentSkills.length} total skills`;
    const activeTasks = getActiveTrackCompletedTaskIds();
    document.getElementById("header-projects-shipped").textContent = String(
      state.shippedProjects.length
    );
    document.getElementById("header-tasks-done").textContent = `${activeTasks.length} roadmap tasks`;

    // Persona active state
    document.querySelectorAll(".btn-persona").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.persona === state.activePersona);
    });

    // Block 6 Resume Preview & Bullet Editor
    renderResumePreview();
    renderBulletEditor();

    // Block 7 Readiness Breakdown & Outreach
    renderJobsBreakdown(breakdown);
    renderOutreachTemplates();

    // Block 8 Agent Context Strip
    document.getElementById("agent-ctx-track").textContent = `Track: ${getTrackTitle(
      state.activeTrackId
    )}`;
    document.getElementById("agent-ctx-skills").textContent = `Skills: ${state.currentSkills.length} (${state.verifiedSkills.length} verified)`;
    document.getElementById("agent-ctx-tasks").textContent = `Tasks Done: ${activeTasks.length}`;
    document.getElementById("agent-ctx-projects").textContent = `Shipped: ${state.shippedProjects.length}`;
    document.getElementById("agent-ctx-opps").textContent = `Saved Opps: ${
      getSavedOpportunityIds().length
    }`;

    renderEcosystemGraph();
    saveState();
  }

  // ========================================================================
  // Accessible Tabs Navigation
  // ========================================================================
  function switchTab(tabId, focusTab = false) {
    const normalized = resolveTabId(tabId);
    state.activeTab = normalized;

    TAB_ORDER.forEach((id) => {
      const tab = document.getElementById(`tab-${id}`);
      const panel = document.getElementById(`panel-${id}`);
      const isSelected = id === normalized;
      if (tab) {
        tab.setAttribute("aria-selected", isSelected ? "true" : "false");
        tab.setAttribute("tabindex", isSelected ? "0" : "-1");
        if (isSelected && focusTab) tab.focus();
      }
      if (panel) {
        panel.hidden = !isSelected;
      }
    });

    renderEcosystemGraph();
    saveState();
  }

  function resolveTabId(raw) {
    const val = String(raw || "").trim().toLowerCase();
    if (TAB_ORDER.includes(val)) return val;
    if (val.includes("discover") || val === "1") return "discover";
    if (val.includes("roadmap") || val === "2") return "roadmap";
    if (val.includes("learn") || val.includes("upskill") || val === "3") return "learn";
    if (val.includes("project") || val.includes("build") || val === "4") return "projects";
    if (val.includes("opportun") || val === "5") return "opportunities";
    if (val.includes("identity") || val.includes("resume") || val === "6") return "identity";
    if (val.includes("job") || val.includes("intern") || val === "7") return "jobs";
    if (val.includes("agent") || val.includes("chat") || val === "8") return "agent";
    return "discover";
  }

  function setupTabs() {
    const tablist = document.getElementById("journey-tablist");
    if (!tablist) return;

    tablist.addEventListener("click", (event) => {
      const btn = event.target.closest('[role="tab"]');
      if (!btn) return;
      switchTab(btn.dataset.tab, false);
    });

    tablist.addEventListener("keydown", (event) => {
      const current = event.target.closest('[role="tab"]');
      if (!current) return;
      const idx = TAB_ORDER.indexOf(current.dataset.tab);
      if (idx === -1) return;

      let nextIdx = null;
      if (event.key === "ArrowRight") nextIdx = (idx + 1) % TAB_ORDER.length;
      else if (event.key === "ArrowLeft")
        nextIdx = (idx - 1 + TAB_ORDER.length) % TAB_ORDER.length;
      else if (event.key === "Home") nextIdx = 0;
      else if (event.key === "End") nextIdx = TAB_ORDER.length - 1;

      if (nextIdx !== null) {
        event.preventDefault();
        switchTab(TAB_ORDER[nextIdx], true);
      }
    });
  }

  // ========================================================================
  // Health & Track Catalog Initialization
  // ========================================================================
  async function checkApiHealth() {
    const pill = document.getElementById("api-health-pill");
    const text = document.getElementById("api-health-text");
    try {
      const data = await apiFetch("/api/health");
      if (pill) {
        pill.classList.remove("health-pill--err");
        pill.classList.add("health-pill--ok");
      }
      if (text) {
        const modeLabel = data && data.gemini_configured ? "API + Gemini Live" : "API Ready";
        text.textContent = modeLabel;
      }
    } catch {
      if (pill) {
        pill.classList.remove("health-pill--ok");
        pill.classList.add("health-pill--err");
      }
      if (text) text.textContent = "API Offline";
    }
  }

  async function loadTracksCatalog() {
    try {
      const data = await apiFetch("/api/tracks");
      const list = Array.isArray(data) ? data : data && Array.isArray(data.tracks) ? data.tracks : [];
      if (list.length > 0) {
        const nextMap = {};
        list.forEach((t) => {
          if (t && t.track_id) nextMap[t.track_id] = t;
        });
        trackCatalog = { ...DEFAULT_TRACK_META, ...nextMap };
        if (!state.discoverResponse) {
          renderCatalogPreviewCards(list);
        }
      }
    } catch {
      // Fallback to built-in track metadata if catalog fetch fails
      if (!state.discoverResponse) {
        const fallbackList = Object.entries(DEFAULT_TRACK_META).map(([track_id, meta]) => ({
          track_id,
          ...meta,
        }));
        renderCatalogPreviewCards(fallbackList);
      }
    }
    updateAllSyncedViews();
  }

  // ========================================================================
  // Block 1: Discover
  // ========================================================================
  function populateDiscoverFormFromState() {
    document.getElementById("profile-name").value = state.studentName || "";
    document.getElementById("profile-year").value = state.yearOfStudy || "3rd Year B.Tech";
    document.getElementById("profile-hours").value = String(state.weeklyHours || 12);
    document.getElementById("profile-timeline").value = String(state.goalTimelineWeeks || 12);
    document.getElementById("profile-interests").value = state.interests.join(", ");
    document.getElementById("profile-skills").value = state.currentSkills.join(", ");
    document.getElementById("profile-confusion").value = state.confusionNote || "";
    renderQuickInputChips();
  }

  function renderQuickInputChips() {
    const interestsRow = document.getElementById("interest-quick-pills");
    const skillsRow = document.getElementById("skill-quick-pills");
    const currentInterests = parseCsvList(document.getElementById("profile-interests").value);
    const currentSkills = parseCsvList(document.getElementById("profile-skills").value);

    interestsRow.replaceChildren();
    SUGGESTED_INTERESTS.forEach((item) => {
      const active = hasSkill(currentInterests, item);
      const btn = el("button", `btn-chip${active ? " is-selected" : ""}`, `+ ${item}`);
      btn.type = "button";
      btn.addEventListener("click", () => {
        const input = document.getElementById("profile-interests");
        const list = parseCsvList(input.value);
        if (!hasSkill(list, item)) list.push(item);
        input.value = list.join(", ");
        state.interests = list;
        renderQuickInputChips();
        saveState();
      });
      interestsRow.appendChild(btn);
    });

    skillsRow.replaceChildren();
    SUGGESTED_SKILLS.forEach((item) => {
      const active = hasSkill(currentSkills, item);
      const btn = el("button", `btn-chip${active ? " is-selected" : ""}`, `+ ${item}`);
      btn.type = "button";
      btn.addEventListener("click", () => {
        const input = document.getElementById("profile-skills");
        const list = parseCsvList(input.value);
        if (!hasSkill(list, item)) list.push(item);
        input.value = list.join(", ");
        state.currentSkills = list;
        renderQuickInputChips();
        updateAllSyncedViews();
      });
      skillsRow.appendChild(btn);
    });
  }

  function renderCatalogPreviewCards(tracks) {
    const container = document.getElementById("discover-tracks-list");
    const secWrap = document.getElementById("discover-secondary-section");
    const secGrid = document.getElementById("discover-secondary-grid");
    container.replaceChildren();
    if (secGrid) secGrid.replaceChildren();

    tracks.forEach((t, idx) => {
      const isCurrent = t.track_id === state.activeTrackId;
      const card = el(
        "article",
        `glass-card track-rec-card${isCurrent ? " is-active-track" : ""}`
      );

      const head = el("div", "track-rec-head");
      const titleWrap = el("div");
      titleWrap.appendChild(el("h3", "card-title", t.title || getTrackTitle(t.track_id)));
      titleWrap.appendChild(el("p", "card-sub", t.tagline || ""));
      head.appendChild(titleWrap);

      if (isCurrent) {
        head.appendChild(el("span", "badge badge--emerald", "Active Track"));
      }
      card.appendChild(head);

      const meta = el("div", "track-meta-row");
      if (t.avg_india_fresher_lpa) {
        meta.appendChild(el("span", "badge badge--cyan", `Avg Fresher: ${t.avg_india_fresher_lpa}`));
      }
      if (t.demand_signal) {
        meta.appendChild(el("span", "badge badge--indigo", t.demand_signal));
      }
      if (meta.childNodes.length > 0) card.appendChild(meta);

      const skills = Array.isArray(t.core_skills) ? t.core_skills : [];
      if (skills.length > 0) {
        const cloud = el("div", "pill-cloud");
        skills.forEach((s) => cloud.appendChild(el("span", "badge badge--cyan", s)));
        card.appendChild(cloud);
      }

      const actions = el("div", "form-actions");
      const btn = el(
        "button",
        `btn ${isCurrent ? "btn--emerald" : "btn--primary"} btn--sm`,
        isCurrent ? "Active — Open Roadmap" : "Activate Track"
      );
      btn.type = "button";
      btn.addEventListener("click", () => activateTrack(t.track_id, true));
      actions.appendChild(btn);
      card.appendChild(actions);

      if (idx === 0 || !secGrid) {
        container.appendChild(card);
      } else {
        secGrid.appendChild(card);
      }
    });

    if (secWrap) secWrap.hidden = tracks.length <= 1;
  }

  function buildDiscoverRecCard(rec) {
    const isCurrent = rec.track_id === state.activeTrackId;
    const card = el(
      "article",
      `glass-card track-rec-card${isCurrent ? " is-active-track" : ""}`
    );

    const head = el("div", "track-rec-head");
    const left = el("div");
    left.appendChild(el("h3", "card-title", rec.title));
    left.appendChild(el("p", "card-sub", rec.tagline));
    head.appendChild(left);
    head.appendChild(el("span", "badge badge--cyan", `${rec.match_score}% Match`));
    card.appendChild(head);

    const meta = el("div", "track-meta-row");
    meta.appendChild(el("span", "badge badge--indigo", `Fresher: ${rec.avg_india_fresher_lpa}`));
    meta.appendChild(el("span", "badge badge--emerald", rec.demand_signal));
    card.appendChild(meta);

    if (rec.score_breakdown && Object.keys(rec.score_breakdown).length > 0) {
      const bdRow = el("div", "fit-breakdown-row");
      bdRow.appendChild(el("span", "badge badge--cyan", `Skills: +${rec.score_breakdown.skill_alignment ?? 0}/45`));
      bdRow.appendChild(el("span", "badge badge--indigo", `Interests: +${rec.score_breakdown.interest_alignment ?? 0}/45`));
      bdRow.appendChild(el("span", "badge badge--emerald", `Baseline: +${rec.score_breakdown.baseline ?? 0}`));
      card.appendChild(bdRow);
    }

    if (rec.why_it_fits) {
      card.appendChild(el("p", "track-why", rec.why_it_fits));
    }

    const skillsWrap = el("div", "pill-cloud");
    (rec.matched_skills || []).forEach((s) =>
      skillsWrap.appendChild(el("span", "badge badge--emerald", `Matched: ${s}`))
    );
    (rec.missing_core_skills || []).forEach((s) =>
      skillsWrap.appendChild(el("span", "badge badge--amber", `Gap: ${s}`))
    );
    card.appendChild(skillsWrap);

    const actions = el("div", "form-actions");
    const btn = el(
      "button",
      `btn ${isCurrent ? "btn--emerald" : "btn--primary"} btn--sm`,
      isCurrent ? "Active Track — View Roadmap" : "Activate Track"
    );
    btn.type = "button";
    btn.addEventListener("click", () => activateTrack(rec.track_id, true));
    actions.appendChild(btn);
    card.appendChild(actions);
    return card;
  }

  function renderDiscoverResults(data) {
    const clarityCard = document.getElementById("discover-clarity-card");
    const claritySummary = document.getElementById("discover-clarity-summary");
    const clarityAssumption = document.getElementById("discover-clarity-assumption");
    const recPill = document.getElementById("discover-recommended-pill");
    const container = document.getElementById("discover-tracks-list");
    const secWrap = document.getElementById("discover-secondary-section");
    const secGrid = document.getElementById("discover-secondary-grid");

    const recs = (data && Array.isArray(data.recommendations)) ? data.recommendations : [];
    if (data && data.clarity_summary) {
      clarityCard.hidden = false;
      claritySummary.textContent = data.clarity_summary;
      recPill.textContent = `Top Fit: ${getTrackTitle(data.recommended_track)}`;
      if (clarityAssumption) {
        clarityAssumption.textContent = (recs[0] && recs[0].assumptions_note) || "";
      }
    } else {
      clarityCard.hidden = true;
    }

    container.replaceChildren();
    if (secGrid) secGrid.replaceChildren();

    recs.forEach((rec, idx) => {
      const card = buildDiscoverRecCard(rec);
      if (idx === 0 || !secGrid) {
        container.appendChild(card);
      } else {
        secGrid.appendChild(card);
      }
    });

    if (secWrap) secWrap.hidden = recs.length <= 1;
  }

  async function runDiscover(navigateAfter = false) {
    const name = document.getElementById("profile-name").value.trim() || "Student Builder";
    const year = document.getElementById("profile-year").value;
    const weeklyHours = Math.min(60, Math.max(2, Number(document.getElementById("profile-hours").value) || 12));
    const goalWeeks = Math.min(52, Math.max(4, Number(document.getElementById("profile-timeline").value) || 12));
    const interests = parseCsvList(document.getElementById("profile-interests").value);
    const currentSkills = parseCsvList(document.getElementById("profile-skills").value);
    const confusionNote = document.getElementById("profile-confusion").value.trim();

    state.studentName = name;
    state.yearOfStudy = year;
    state.weeklyHours = weeklyHours;
    state.goalTimelineWeeks = goalWeeks;
    state.interests = interests;
    state.currentSkills = currentSkills;
    state.confusionNote = confusionNote;
    updateAllSyncedViews();

    setLoading("discover-loading", true);
    try {
      const res = await apiFetch("/api/discover", {
        method: "POST",
        body: {
          name,
          year_of_study: year,
          interests,
          current_skills: currentSkills,
          weekly_hours: weeklyHours,
          goal_timeline_weeks: goalWeeks,
          career_confusion_note: confusionNote,
        },
      });
      state.discovered = true;
      state.discoverResponse = res;
      if (res && res.recommended_track && !navigateAfter) {
        state.activeTrackId = res.recommended_track;
      }
      renderDiscoverResults(res);
      updateAllSyncedViews();
      await loadTrackPipelineData();
      showToast(`Discovery complete! Top match: ${getTrackTitle(res.recommended_track)}`);
    } catch (err) {
      showError(`Discover failed: ${err.message}`);
    } finally {
      setLoading("discover-loading", false);
    }
  }

  function hideDynamicResultPanels(clearInputs = false) {
    ["ats-results-card", "interview-eval-result", "jd-match-results", "github-results-box"].forEach(
      (id) => {
        const node = document.getElementById(id);
        if (node) node.hidden = true;
      }
    );
    if (!clearInputs) return;
    pendingAgentAction = null;
    const confirmBox = document.getElementById("agent-confirm-box");
    if (confirmBox) confirmBox.hidden = true;
    [
      "github-username-input",
      "jd-xray-input",
      "interview-answer",
      "agent-message-input",
      "quick-ask-input",
      "outreach-recipient",
      "outreach-company",
    ].forEach((id) => {
      const input = document.getElementById(id);
      if (input) input.value = "";
    });
  }

  async function activateTrack(trackId, goToRoadmap = false) {
    const trackChanged = state.activeTrackId !== trackId;
    state.activeTrackId = trackId;
    if (trackChanged) {
      state.atsResult = null;
      hideDynamicResultPanels(false);
    }
    if (state.discoverResponse) {
      renderDiscoverResults(state.discoverResponse);
    } else {
      const fallbackList = Object.entries(trackCatalog).map(([id, meta]) => ({
        track_id: id,
        ...meta,
      }));
      renderCatalogPreviewCards(fallbackList);
    }
    updateAllSyncedViews();
    await loadTrackPipelineData();
    showToast(`Activated track: ${getTrackTitle(trackId)}`);
    if (goToRoadmap) {
      switchTab("roadmap", true);
    }
  }

  // ========================================================================
  // Block 2: Roadmap
  // ========================================================================
  async function loadRoadmap() {
    setLoading("roadmap-loading", true);
    try {
      const data = await apiFetch("/api/roadmap", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          current_skills: state.currentSkills,
          weekly_hours: state.weeklyHours,
          completed_task_ids: getActiveTrackCompletedTaskIds(),
        },
      });
      state.roadmapData = data;
      renderRoadmap(data);
      updateAllSyncedViews();
    } catch (err) {
      showError(`Roadmap error: ${err.message}`);
    } finally {
      setLoading("roadmap-loading", false);
    }
  }

  function renderRoadmap(data) {
    if (!data) return;
    document.getElementById("roadmap-track-title").textContent =
      data.track_title || getTrackTitle(data.track_id);
    document.getElementById("roadmap-weeks-pill").textContent = `${data.total_weeks} Weeks`;
    document.getElementById("roadmap-percent-pill").textContent = `${data.completion_percent}% Done`;
    document.getElementById("roadmap-progress-bar").style.width = `${data.completion_percent}%`;
    document.getElementById("roadmap-next-action").textContent =
      data.next_best_action || "Complete the next milestone to accelerate readiness.";

    const grid = document.getElementById("roadmap-phases-grid");
    grid.replaceChildren();

    const phaseNames = {
      1: "Phase 1 · Foundations",
      2: "Phase 2 · Core Mastery",
      3: "Phase 3 · Applied Build",
      4: "Phase 4 · Launch & Hiring",
    };

    const tasks = Array.isArray(data.tasks) ? data.tasks : [];
    for (let phaseNum = 1; phaseNum <= 4; phaseNum++) {
      const phaseTasks = tasks.filter((t) => t.phase === phaseNum);
      const col = el("section", "glass-card phase-column");

      const header = el("div", "phase-header");
      header.appendChild(el("h3", "card-title", phaseNames[phaseNum] || `Phase ${phaseNum}`));
      const doneCount = phaseTasks.filter(
        (t) => t.completed || state.completedTaskIds.includes(t.task_id)
      ).length;
      header.appendChild(
        el("span", "badge badge--indigo", `${doneCount}/${phaseTasks.length}`)
      );
      col.appendChild(header);

      if (phaseTasks.length === 0) {
        col.appendChild(el("p", "card-sub", "No milestones in this phase."));
      } else {
        phaseTasks.forEach((task) => {
          const checked =
            Boolean(task.completed) || state.completedTaskIds.includes(task.task_id);
          const item = el("div", `task-item${checked ? " is-completed" : ""}`);

          const cbId = `roadmap-task-${task.task_id}`;
          const cb = document.createElement("input");
          cb.type = "checkbox";
          cb.id = cbId;
          cb.className = "task-checkbox";
          cb.checked = checked;
          cb.addEventListener("change", () => toggleRoadmapTask(task, cb.checked));

          const body = el("div", "task-body");
          const label = el("label", "task-title-label", task.title);
          label.setAttribute("for", cbId);
          body.appendChild(label);
          body.appendChild(el("p", "task-deliverable", task.deliverable));

          const tags = el("div", "task-tags");
          tags.appendChild(el("span", "badge badge--cyan", task.linked_skill));
          tags.appendChild(el("span", "badge badge--amber", `${task.estimated_hours}h`));
          body.appendChild(tags);

          item.appendChild(cb);
          item.appendChild(body);
          col.appendChild(item);
        });
      }
      grid.appendChild(col);
    }
  }

  async function toggleRoadmapTask(task, isChecked) {
    if (isChecked) {
      if (!state.completedTaskIds.includes(task.task_id)) {
        state.completedTaskIds = [...state.completedTaskIds, task.task_id];
      }
      if (task.linked_skill && addSkillToState(task.linked_skill)) {
        populateDiscoverFormFromState();
        showToast(`Completed milestone & added skill: ${task.linked_skill}`);
      } else {
        showToast(`Milestone completed: ${task.title}`);
      }
    } else {
      state.completedTaskIds = state.completedTaskIds.filter((id) => id !== task.task_id);
    }
    updateAllSyncedViews();
    await loadRoadmap();
    renderSkillGapMatrix();
  }

  // ========================================================================
  // Block 3: Learn & Upskill
  // ========================================================================
  async function loadLearnModules() {
    setLoading("learn-loading", true);
    try {
      const data = await apiFetch(`/api/learn/${encodeURIComponent(state.activeTrackId)}`);
      state.learnModules = (data && Array.isArray(data.modules)) ? data.modules : [];
      if (
        state.learnModules.length > 0 &&
        (!state.selectedQuizSkill ||
          !state.learnModules.some((m) => m.skill === state.selectedQuizSkill))
      ) {
        state.selectedQuizSkill = state.learnModules[0].skill;
      }
      renderSkillGapMatrix();
      renderLearnModules();
      renderQuizPanel();
    } catch (err) {
      showError(`Learn modules error: ${err.message}`);
    } finally {
      setLoading("learn-loading", false);
    }
  }

  function selectQuizSkillAndFocus(skillName) {
    state.selectedQuizSkill = skillName;
    const resultBox = document.getElementById("quiz-result-box");
    if (resultBox) resultBox.hidden = true;
    renderLearnModules();
    renderQuizPanel();
    const quizHeading = document.getElementById("quiz-skill-heading");
    if (quizHeading) {
      quizHeading.setAttribute("tabindex", "-1");
      quizHeading.focus();
    }
    announce(`Loaded 3-question verification quiz for ${skillName}.`);
  }

  function renderSkillGapMatrix() {
    const cloud = document.getElementById("learn-skill-gaps");
    cloud.replaceChildren();
    const meta =
      trackCatalog[state.activeTrackId] ||
      DEFAULT_TRACK_META[state.activeTrackId] ||
      DEFAULT_TRACK_META.ai_ml_engineer;
    const coreSkills = Array.isArray(meta.core_skills) ? meta.core_skills : [];
    if (coreSkills.length === 0) {
      cloud.appendChild(el("span", "card-sub", "No track skills loaded yet."));
      return;
    }

    coreSkills.forEach((skill) => {
      const isGithubProven = (state.githubProvenSkills || []).some((s) => skillMatches(s, skill));
      const isVerified = (state.verifiedSkills || []).some((s) => skillMatches(s, skill));
      const hasCurrent = (state.currentSkills || []).some((s) => skillMatches(s, skill));
      const matchingMod = (state.learnModules || []).find(
        (m) => normalizeSkill(m.skill) === normalizeSkill(skill) || skillMatches(m.skill, skill)
      );

      let cls = "badge badge--amber";
      let statusLabel = `${skill} · Gap`;
      if (isGithubProven) {
        cls = "badge badge--emerald";
        statusLabel = `${skill} · GitHub-Proven`;
      } else if (isVerified) {
        cls = "badge badge--emerald";
        statusLabel = `${skill} · Quiz-Verified`;
      } else if (hasCurrent) {
        cls = "badge badge--cyan";
        statusLabel = `${skill} · Self-Reported`;
      }

      if (matchingMod) {
        const btn = el("button", `${cls} badge--interactive`, `${statusLabel} · Quiz →`);
        btn.type = "button";
        btn.addEventListener("click", () => selectQuizSkillAndFocus(matchingMod.skill));
        cloud.appendChild(btn);
      } else {
        cloud.appendChild(el("span", cls, statusLabel));
      }
    });
  }

  function renderLearnModules() {
    const list = document.getElementById("learn-modules-list");
    list.replaceChildren();

    (state.learnModules || []).forEach((mod) => {
      const isSelected = mod.skill === state.selectedQuizSkill;
      const isVerified = hasSkill(state.verifiedSkills, mod.skill);
      const card = el("article", `glass-card module-card${isSelected ? " is-selected" : ""}`);

      const head = el("div", "card-head-between");
      head.appendChild(el("h3", "card-title", mod.skill));
      head.appendChild(
        el(
          "span",
          `badge ${isVerified ? "badge--emerald" : "badge--amber"}`,
          isVerified ? "Verified" : "Needs Quiz"
        )
      );
      card.appendChild(head);
      card.appendChild(el("p", "card-sub", mod.summary));

      const resList = el("ul", "resource-links");
      (mod.resources || []).forEach((r) => {
        const li = document.createElement("li");
        if (isSafeHttpUrl(r.url)) {
          const link = el("a", "", r.title || r.url);
          link.href = r.url;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          li.appendChild(link);
        } else {
          li.textContent = r.title || "Resource";
        }
        resList.appendChild(li);
      });
      card.appendChild(resList);

      const actions = el("div", "form-actions");
      const btn = el(
        "button",
        `btn ${isSelected ? "btn--secondary" : "btn--primary"} btn--sm`,
        isSelected ? "Active in Quiz Panel" : "Take 3-Question Quiz"
      );
      btn.type = "button";
      btn.addEventListener("click", () => selectQuizSkillAndFocus(mod.skill));
      actions.appendChild(btn);
      card.appendChild(actions);

      list.appendChild(card);
    });
  }

  function renderQuizPanel() {
    const heading = document.getElementById("quiz-skill-heading");
    const form = document.getElementById("learn-quiz-form");
    const container = document.getElementById("quiz-questions-container");
    const resultBox = document.getElementById("quiz-result-box");

    const mod = (state.learnModules || []).find((m) => m.skill === state.selectedQuizSkill);
    if (!mod || !Array.isArray(mod.questions) || mod.questions.length === 0) {
      heading.textContent = "Select a module to start verification";
      form.hidden = true;
      return;
    }

    heading.textContent = `Verify Skill: ${mod.skill}`;
    form.hidden = false;
    resultBox.hidden = true;
    container.replaceChildren();

    mod.questions.forEach((q, qIdx) => {
      const fieldset = el("fieldset", "quiz-question-fieldset");
      const legend = el("legend", "", `Q${qIdx + 1}. ${q.prompt}`);
      fieldset.appendChild(legend);

      const optsWrap = el("div", "quiz-options-list");
      (q.options || []).forEach((optText, optIdx) => {
        const inputId = `quiz-q-${qIdx}-opt-${optIdx}`;
        const row = el("label", "quiz-option-row");
        row.setAttribute("for", inputId);

        const radio = document.createElement("input");
        radio.type = "radio";
        radio.name = `quiz_q_${qIdx}`;
        radio.id = inputId;
        radio.value = String(optIdx);
        if (optIdx === 0) radio.required = true;

        row.appendChild(radio);
        row.appendChild(el("span", "", optText));
        optsWrap.appendChild(row);
      });
      fieldset.appendChild(optsWrap);
      container.appendChild(fieldset);
    });
  }

  async function submitSkillQuiz(event) {
    event.preventDefault();
    const mod = (state.learnModules || []).find((m) => m.skill === state.selectedQuizSkill);
    if (!mod) return;

    const answers = [];
    for (let i = 0; i < mod.questions.length; i++) {
      const selected = document.querySelector(`input[name="quiz_q_${i}"]:checked`);
      if (!selected) {
        showError(`Please select an answer for Question ${i + 1}.`);
        return;
      }
      answers.push(Number(selected.value));
    }

    const submitBtn = document.getElementById("btn-submit-quiz");
    submitBtn.disabled = true;
    try {
      const result = await apiFetch("/api/learn/quiz", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          skill_name: mod.skill,
          answers,
        },
      });

      const resultBox = document.getElementById("quiz-result-box");
      resultBox.replaceChildren();
      resultBox.hidden = false;

      const top = el("div", "card-head-between");
      top.appendChild(
        el(
          "strong",
          "",
          `Score: ${result.score_percent}% (${result.correct_count}/${result.total_questions})`
        )
      );
      top.appendChild(
        el(
          "span",
          `badge ${result.badge_unlocked ? "badge--emerald" : "badge--amber"}`,
          result.badge_unlocked ? "Badge Unlocked!" : "Keep Practicing"
        )
      );
      resultBox.appendChild(top);
      resultBox.appendChild(el("p", "", result.feedback));
      resultBox.appendChild(
        el("p", "card-sub", `Next topic: ${result.next_recommended_topic}`)
      );

      if (result.badge_unlocked) {
        if (!hasSkill(state.verifiedSkills, result.skill_name)) {
          state.verifiedSkills = [...state.verifiedSkills, result.skill_name];
        }
        if (result.evidence_token && !state.evidenceTokens.includes(result.evidence_token)) {
          state.evidenceTokens = [...state.evidenceTokens, result.evidence_token];
        }
        addSkillToState(result.skill_name);
        populateDiscoverFormFromState();
        renderSkillGapMatrix();
        renderLearnModules();
        updateAllSyncedViews();
        showToast(`Verified Badge unlocked for ${result.skill_name}!`);
      }
    } catch (err) {
      showError(`Quiz grading failed: ${err.message}`);
    } finally {
      submitBtn.disabled = false;
    }
  }

  // ========================================================================
  // Block 4: Build & Showcase
  // ========================================================================
  async function loadProjects() {
    setLoading("projects-loading", true);
    try {
      const data = await apiFetch(`/api/projects/${encodeURIComponent(state.activeTrackId)}`);
      state.projectsData = (data && Array.isArray(data.projects)) ? data.projects : [];
      renderProjects();
    } catch (err) {
      showError(`Projects error: ${err.message}`);
    } finally {
      setLoading("projects-loading", false);
    }
  }

  function renderProjects() {
    const grid = document.getElementById("projects-grid");
    grid.replaceChildren();

    (state.projectsData || []).forEach((proj) => {
      const isShipped = state.shippedProjects.some((p) => p.project_id === proj.project_id);
      const card = el("article", `glass-card project-card${isShipped ? " is-shipped" : ""}`);

      const top = el("div", "stack-col");
      const head = el("div", "card-head-between");
      head.appendChild(el("h3", "card-title", proj.title));
      head.appendChild(
        el(
          "span",
          `badge ${isShipped ? "badge--emerald" : "badge--indigo"}`,
          isShipped ? "Shipped · In Resume" : proj.difficulty
        )
      );
      top.appendChild(head);
      top.appendChild(el("p", "card-sub", proj.impact_summary));

      const stackCloud = el("div", "pill-cloud");
      (proj.tech_stack || []).forEach((tech) =>
        stackCloud.appendChild(el("span", "badge badge--cyan", tech))
      );
      top.appendChild(stackCloud);

      const delivList = el("ul", "project-deliverables");
      (proj.deliverables || []).forEach((d) => delivList.appendChild(el("li", "", d)));
      top.appendChild(delivList);

      const bulletBox = el("div", "bullet-preview-box");
      bulletBox.appendChild(el("strong", "", "Resume Bullet: "));
      bulletBox.appendChild(document.createTextNode(proj.resume_bullet || ""));
      top.appendChild(bulletBox);

      card.appendChild(top);

      const actions = el("div", "form-actions");
      const shipBtn = el(
        "button",
        `btn ${isShipped ? "btn--ghost" : "btn--emerald"} btn--sm`,
        isShipped ? "Unmark Shipped" : "Mark Project Shipped"
      );
      shipBtn.type = "button";
      shipBtn.addEventListener("click", () => toggleShippedProject(proj));
      actions.appendChild(shipBtn);

      if (isShipped) {
        const viewBtn = el("button", "btn btn--secondary btn--sm", "View in Resume");
        viewBtn.type = "button";
        viewBtn.addEventListener("click", () => switchTab("identity", true));
        actions.appendChild(viewBtn);
      }

      card.appendChild(actions);
      grid.appendChild(card);
    });
  }

  function toggleShippedProject(proj) {
    const exists = state.shippedProjects.some((p) => p.project_id === proj.project_id);
    if (!exists) {
      state.shippedProjects = [
        ...state.shippedProjects,
        {
          project_id: proj.project_id,
          title: proj.title,
          tech_stack: proj.tech_stack || [],
          resume_bullet: proj.resume_bullet || "",
        },
      ];
      if (proj.resume_bullet && !state.resumeBullets.includes(proj.resume_bullet)) {
        state.resumeBullets = [proj.resume_bullet, ...state.resumeBullets];
      }
      (proj.tech_stack || []).slice(0, 3).forEach((tech) => addSkillToState(tech));
      populateDiscoverFormFromState();
      showToast(`Shipped "${proj.title}" & synced bullet to Block 6 Resume!`);
    } else {
      state.shippedProjects = state.shippedProjects.filter(
        (p) => p.project_id !== proj.project_id
      );
      if (proj.resume_bullet) {
        state.resumeBullets = state.resumeBullets.filter((b) => b !== proj.resume_bullet);
      }
      showToast(`Removed "${proj.title}" from shipped projects.`);
    }
    renderProjects();
    updateAllSyncedViews();
  }

  // ========================================================================
  // Block 5: Opportunities
  // ========================================================================
  async function loadOpportunities() {
    setLoading("opportunities-loading", true);
    try {
      const skillsParam = encodeURIComponent(state.currentSkills.join(","));
      const trackParam = encodeURIComponent(state.activeTrackId);
      const data = await apiFetch(
        `/api/opportunities?track_id=${trackParam}&skills=${skillsParam}`
      );
      state.opportunitiesData =
        data && Array.isArray(data.opportunities) ? data.opportunities : [];
      renderOpportunities();
    } catch (err) {
      showError(`Opportunities error: ${err.message}`);
    } finally {
      setLoading("opportunities-loading", false);
    }
  }

  function buildOpportunityStatusControl(opp) {
    const statusRow = el("div", "opp-status-row");
    const selectId = `opp-status-${opp.id}`;
    const label = el("label", "telemetry-label", "Track Application");
    label.setAttribute("for", selectId);

    const select = document.createElement("select");
    select.id = selectId;
    select.className = "opp-status-select";
    ["Not Tracked", "Saved", "Applied", "Interviewing"].forEach((optVal) => {
      const opt = document.createElement("option");
      opt.value = optVal;
      opt.textContent = optVal;
      select.appendChild(opt);
    });
    select.value = state.opportunityStatuses[opp.id] || "Not Tracked";
    select.addEventListener("change", () => {
      if (select.value === "Not Tracked") {
        delete state.opportunityStatuses[opp.id];
      } else {
        state.opportunityStatuses[opp.id] = select.value;
      }
      updateAllSyncedViews();
      showToast(`Updated "${opp.title}" status: ${select.value}`);
    });

    statusRow.appendChild(label);
    statusRow.appendChild(select);
    return statusRow;
  }

  function buildOpportunityCard(opp) {
    const card = el("article", "glass-card opportunity-card");
    const top = el("div", "stack-col");

    const head = el("div", "card-head-between");
    head.appendChild(el("h3", "card-title", opp.title));
    head.appendChild(el("span", "badge badge--emerald", `${opp.fit_score}% Fit`));
    top.appendChild(head);

    const meta = el("div", "track-meta-row");
    meta.appendChild(el("span", "badge badge--indigo", opp.category));
    meta.appendChild(el("span", "badge badge--amber", `Deadline: ${opp.deadline}`));
    meta.appendChild(el("span", "badge badge--cyan", opp.location));
    top.appendChild(meta);

    top.appendChild(el("p", "card-sub", opp.apply_hint));

    const matched = el("div", "pill-cloud");
    (opp.matched_skills || []).forEach((s) =>
      matched.appendChild(el("span", "badge badge--emerald", `Match: ${s}`))
    );
    top.appendChild(matched);

    if (isSafeHttpUrl(opp.url)) {
      const link = el("a", "", "View Official Program Page");
      link.href = opp.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      top.appendChild(link);
    }

    card.appendChild(top);
    card.appendChild(buildOpportunityStatusControl(opp));
    return card;
  }

  function renderOpportunities() {
    const filterBar = document.getElementById("opportunities-filter-bar");
    const grid = document.getElementById("opportunities-grid");
    filterBar.replaceChildren();
    grid.replaceChildren();

    const opps = state.opportunitiesData || [];
    const categories = ["All", ...uniqueCaseInsensitive(opps.map((o) => o.category))];
    if (!categories.includes(state.opportunityFilter)) state.opportunityFilter = "All";

    categories.forEach((cat) => {
      const btn = el(
        "button",
        `btn-chip${state.opportunityFilter === cat ? " is-selected" : ""}`,
        cat
      );
      btn.type = "button";
      btn.addEventListener("click", () => {
        state.opportunityFilter = cat;
        renderOpportunities();
      });
      filterBar.appendChild(btn);
    });

    const filtered =
      state.opportunityFilter === "All"
        ? opps
        : opps.filter((o) => o.category === state.opportunityFilter);

    filtered.forEach((opp) => grid.appendChild(buildOpportunityCard(opp)));
  }

  // ========================================================================
  // Block 6: Identity, ATS Resume & Export
  // ========================================================================
  function renderBulletEditor() {
    const list = document.getElementById("resume-bullets-editor-list");
    if (!list) return;
    list.replaceChildren();

    if (state.resumeBullets.length === 0) {
      list.appendChild(
        el("li", "bullet-editor-item", "No bullets yet. Ship a project in Block 4 or add one above.")
      );
      return;
    }

    state.resumeBullets.forEach((bullet, idx) => {
      const li = el("li", "bullet-editor-item");
      li.appendChild(el("span", "", bullet));

      const rmBtn = el("button", "btn btn--ghost btn--sm", "Remove");
      rmBtn.type = "button";
      rmBtn.setAttribute("aria-label", `Remove bullet ${idx + 1}`);
      rmBtn.addEventListener("click", () => {
        state.resumeBullets = state.resumeBullets.filter((_, i) => i !== idx);
        updateAllSyncedViews();
      });
      li.appendChild(rmBtn);
      list.appendChild(li);
    });
  }

  function formatResumeSkillBadge(skill) {
    if (hasSkill(state.githubProvenSkills, skill)) {
      return { cls: "badge--emerald", label: `${skill} (GitHub-Proven)` };
    }
    if (hasSkill(state.verifiedSkills, skill)) {
      return { cls: "badge--emerald", label: `${skill} (Quiz-Verified)` };
    }
    return { cls: "badge--cyan", label: `${skill} (Self-Reported)` };
  }

  function sanitizeMarkdownText(text) {
    return String(text || "")
      .replace(/[\r\n]+/g, " ")
      .replace(/([\\`*_[\]<>|#])/g, "\\$1")
      .replace(/^(\s*)[>+\-]/g, "$1\\$&")
      .trim();
  }

  function renderResumePreview() {
    document.getElementById("resume-preview-name").textContent =
      state.studentName || "Student Builder";
    document.getElementById("resume-preview-meta").textContent = `${
      state.yearOfStudy
    } · Target Track: ${getTrackTitle(state.activeTrackId)}`;

    const headlineEl = document.getElementById("resume-preview-headline");
    if (state.atsResult && state.atsResult.linkedin_headline) {
      headlineEl.hidden = false;
      headlineEl.textContent = state.atsResult.linkedin_headline;
    } else {
      headlineEl.hidden = true;
    }

    const skillsEl = document.getElementById("resume-preview-skills");
    skillsEl.replaceChildren();
    state.currentSkills.forEach((skill) => {
      const badge = formatResumeSkillBadge(skill);
      skillsEl.appendChild(el("span", `badge ${badge.cls}`, badge.label));
    });

    const projEl = document.getElementById("resume-preview-projects");
    projEl.replaceChildren();
    if (state.shippedProjects.length === 0) {
      projEl.appendChild(
        el(
          "li",
          "",
          "No shipped projects yet — mark any capstone as shipped in Block 4 to auto-sync here."
        )
      );
    } else {
      state.shippedProjects.forEach((p) => {
        const li = document.createElement("li");
        const strong = el("strong", "", `${p.title}: `);
        li.appendChild(strong);
        li.appendChild(
          document.createTextNode(p.resume_bullet || (p.tech_stack || []).join(", "))
        );
        projEl.appendChild(li);
      });
    }

    const bulletsEl = document.getElementById("resume-preview-bullets");
    bulletsEl.replaceChildren();
    if (state.resumeBullets.length === 0) {
      bulletsEl.appendChild(el("li", "", "Add impact bullets on the left to populate."));
    } else {
      state.resumeBullets.forEach((b) => bulletsEl.appendChild(el("li", "", b)));
    }
  }

  async function runAtsAudit() {
    setLoading("ats-loading", true);
    try {
      const data = await apiFetch("/api/identity/ats", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          student_name: state.studentName,
          skills: state.currentSkills,
          shipped_projects: state.shippedProjects.map((p) => p.title),
          bullets: state.resumeBullets,
        },
      });
      state.atsResult = data;
      renderAtsResults(data);
      updateAllSyncedViews();
      showToast(`ATS Audit complete: ${data.ats_score}/100`);
    } catch (err) {
      showError(`ATS Audit failed: ${err.message}`);
    } finally {
      setLoading("ats-loading", false);
    }
  }

  function renderAtsResults(data) {
    if (!data) return;
    const card = document.getElementById("ats-results-card");
    card.hidden = false;

    document.getElementById("ats-score-value").textContent = `${data.ats_score}/100`;
    const atsBar = document.getElementById("ats-score-bar");
    if (atsBar) {
      atsBar.style.width = `${data.ats_score}%`;
      const atsTrack = atsBar.closest('[role="progressbar"]');
      if (atsTrack) atsTrack.setAttribute("aria-valuenow", String(data.ats_score));
    }
    document.getElementById("ats-linkedin-headline").textContent = data.linkedin_headline || "";
    document.getElementById("ats-elevator-pitch").textContent = data.elevator_pitch || "";

    const missingCloud = document.getElementById("ats-missing-keywords");
    missingCloud.replaceChildren();
    (data.missing_keywords || []).forEach((kw) => {
      const btn = el("button", "btn-chip", `+ Add ${kw}`);
      btn.type = "button";
      btn.addEventListener("click", () => {
        if (addSkillToState(kw)) {
          populateDiscoverFormFromState();
          updateAllSyncedViews();
          showToast(`Added "${kw}" to your skills!`);
        }
      });
      missingCloud.appendChild(btn);
    });

    const reviewsWrap = document.getElementById("ats-bullet-reviews");
    reviewsWrap.replaceChildren();
    (data.bullet_reviews || []).forEach((rev) => {
      const box = el("div", "bullet-review-card");
      const top = el("div", "card-head-between");
      top.appendChild(el("span", "badge badge--indigo", `Score: ${rev.score}/100`));
      top.appendChild(el("span", "badge badge--amber", rev.issue));
      box.appendChild(top);

      box.appendChild(el("p", "card-sub", `Original: ${rev.original}`));
      box.appendChild(el("p", "", `Suggested Rewrite: ${rev.improved}`));

      const applyBtn = el("button", "btn btn--emerald btn--sm", "Apply Rewrite to Resume");
      applyBtn.type = "button";
      applyBtn.addEventListener("click", () => {
        const idx = state.resumeBullets.indexOf(rev.original);
        if (idx !== -1) {
          state.resumeBullets[idx] = rev.improved;
        } else if (!state.resumeBullets.includes(rev.improved)) {
          state.resumeBullets = [rev.improved, ...state.resumeBullets];
        }
        updateAllSyncedViews();
        showToast("Applied ATS rewrite to your resume!");
      });
      box.appendChild(applyBtn);
      reviewsWrap.appendChild(box);
    });
  }

  function downloadFile(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  function exportResumeMarkdown() {
    const safeName = sanitizeMarkdownText(state.studentName || "Student Builder");
    const safeYear = sanitizeMarkdownText(state.yearOfStudy || "");
    const safeTrack = sanitizeMarkdownText(getTrackTitle(state.activeTrackId));
    const lines = [
      `# ${safeName}`,
      `**${safeYear}** | Target Track: **${safeTrack}**`,
      "",
    ];
    if (state.atsResult && state.atsResult.linkedin_headline) {
      lines.push(`> ${sanitizeMarkdownText(state.atsResult.linkedin_headline)}`, "");
    }
    lines.push("## Skills");
    lines.push(
      state.currentSkills.length > 0
        ? state.currentSkills
            .map((s) => sanitizeMarkdownText(formatResumeSkillBadge(s).label))
            .join(" • ")
        : "No skills added yet."
    );
    lines.push("", "## Shipped Projects");
    if (state.shippedProjects.length === 0) {
      lines.push("- No shipped projects added yet.");
    } else {
      state.shippedProjects.forEach((p) => {
        const title = sanitizeMarkdownText(p.title);
        const detail = sanitizeMarkdownText(p.resume_bullet || (p.tech_stack || []).join(", "));
        lines.push(`- **${title}**: ${detail}`);
      });
    }
    lines.push("", "## Impact & Experience Bullets");
    if (state.resumeBullets.length === 0) {
      lines.push("- No experience or proof bullets added yet.");
    } else {
      state.resumeBullets.forEach((b) => lines.push(`- ${sanitizeMarkdownText(b)}`));
    }

    downloadFile("careeros-resume.md", lines.join("\n"), "text/markdown;charset=utf-8");
    showToast("Exported careeros-resume.md");
  }

  function exportResumeHtml() {
    const safeName = escapeHtml(state.studentName || "Student Builder");
    const safeMeta = escapeHtml(`${state.yearOfStudy} | ${getTrackTitle(state.activeTrackId)}`);
    const safeHeadline =
      state.atsResult && state.atsResult.linkedin_headline
        ? `<p class="headline">${escapeHtml(state.atsResult.linkedin_headline)}</p>`
        : "";
    const skillsHtml = state.currentSkills
      .map((s) => `<span class="skill">${escapeHtml(formatResumeSkillBadge(s).label)}</span>`)
      .join(" ");
    const projectsHtml = state.shippedProjects
      .map(
        (p) =>
          `<li><strong>${escapeHtml(p.title)}:</strong> ${escapeHtml(
            p.resume_bullet || (p.tech_stack || []).join(", ")
          )}</li>`
      )
      .join("");
    const bulletsHtml = state.resumeBullets
      .map((b) => `<li>${escapeHtml(b)}</li>`)
      .join("");

    const doc = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>${safeName} — ATS Resume</title>
<style>
  body { font-family: Arial, Helvetica, sans-serif; color: #111827; max-width: 820px; margin: 36px auto; padding: 0 20px; line-height: 1.5; }
  h1 { margin: 0 0 4px; font-size: 26px; }
  .meta { color: #374151; margin: 0 0 8px; font-size: 14px; }
  .headline { color: #0369a1; font-size: 14px; margin: 0 0 16px; }
  h2 { font-size: 14px; text-transform: uppercase; letter-spacing: 0.06em; border-bottom: 1px solid #d1d5db; padding-bottom: 4px; margin-top: 22px; }
  .skill { display: inline-block; background: #f3f4f6; border: 1px solid #d1d5db; border-radius: 4px; padding: 2px 8px; margin: 2px 4px 2px 0; font-size: 13px; }
  ul { padding-left: 20px; }
  li { margin-bottom: 6px; font-size: 14px; }
</style>
</head>
<body>
  <h1>${safeName}</h1>
  <p class="meta">${safeMeta}</p>
  ${safeHeadline}
  <h2>Skills</h2>
  <div>${skillsHtml}</div>
  <h2>Shipped Projects</h2>
  <ul>${projectsHtml || "<li>No shipped projects yet.</li>"}</ul>
  <h2>Experience &amp; Proof Bullets</h2>
  <ul>${bulletsHtml || "<li>No experience or proof bullets added yet.</li>"}</ul>
</body>
</html>`;

    downloadFile("careeros-resume.html", doc, "text/html;charset=utf-8");
    showToast("Exported careeros-resume.html");
  }

  // ========================================================================
  // Block 7: Internships, Mock Interviews & Cold Outreach
  // ========================================================================
  function renderJobsBreakdown(breakdown) {
    const grid = document.getElementById("jobs-readiness-breakdown");
    if (!grid) return;
    grid.replaceChildren();

    breakdown.segments.forEach((seg) => {
      const box = el("div", "breakdown-item");
      const top = el("div", "breakdown-top");
      top.appendChild(el("span", "", seg.label));
      top.appendChild(el("strong", "", `${seg.value}/${seg.max}`));
      box.appendChild(top);

      const pct = Math.round((seg.value / seg.max) * 100);
      const track = el("div", "readiness-bar-track");
      track.setAttribute("role", "progressbar");
      track.setAttribute("aria-valuemin", "0");
      track.setAttribute("aria-valuemax", "100");
      track.setAttribute("aria-valuenow", String(pct));
      track.setAttribute("aria-label", seg.label);
      const fill = el("div", "readiness-bar-fill");
      fill.style.width = `${pct}%`;
      track.appendChild(fill);
      box.appendChild(track);
      grid.appendChild(box);
    });

    const assumptionsEl = document.getElementById("jobs-readiness-assumptions");
    if (assumptionsEl) {
      assumptionsEl.replaceChildren();
      (breakdown.assumptions || []).forEach((note) => {
        assumptionsEl.appendChild(el("li", "", note));
      });
    }
  }

  async function loadJobsData() {
    setLoading("jobs-loading", true);
    try {
      const data = await apiFetch(`/api/jobs/${encodeURIComponent(state.activeTrackId)}`);
      const rawTemplates = data ? data.outreach_templates : null;
      let normalizedTemplates = [];
      if (Array.isArray(rawTemplates)) {
        normalizedTemplates = rawTemplates;
      } else if (rawTemplates && typeof rawTemplates === "object") {
        const labelMap = { cold_dm: "Direct Cold DM", referral_note: "Warm Referral Note" };
        normalizedTemplates = Object.entries(rawTemplates).map(([key, body]) => ({
          title: labelMap[key] || key.replace(/_/g, " ").toUpperCase(),
          body: String(body || ""),
        }));
      }
      state.jobsData = {
        questions: (data && Array.isArray(data.questions)) ? data.questions : [],
        outreach_templates: normalizedTemplates,
      };
      renderInterviewQuestionSelector();
      renderOutreachTemplates();
    } catch (err) {
      showError(`Jobs prep error: ${err.message}`);
    } finally {
      setLoading("jobs-loading", false);
    }
  }

  function renderInterviewQuestionSelector() {
    const select = document.getElementById("interview-question-select");
    select.replaceChildren();
    const questions = state.jobsData.questions || [];
    if (questions.length === 0) return;

    questions.forEach((q) => {
      const opt = document.createElement("option");
      opt.value = q.question_id;
      opt.textContent = `[${q.category}] ${q.prompt}`;
      select.appendChild(opt);
    });

    if (
      !state.selectedQuestionId ||
      !questions.some((q) => q.question_id === state.selectedQuestionId)
    ) {
      state.selectedQuestionId = questions[0].question_id;
    }
    select.value = state.selectedQuestionId;
    renderSelectedQuestionPreview();
  }

  function renderSelectedQuestionPreview() {
    const q = (state.jobsData.questions || []).find(
      (item) => item.question_id === state.selectedQuestionId
    );
    if (!q) return;
    document.getElementById("interview-question-category").textContent = q.category;
    document.getElementById("interview-question-prompt").textContent = q.prompt;

    const kwWrap = document.getElementById("interview-focus-keywords");
    kwWrap.replaceChildren();
    (q.focus_keywords || []).forEach((kw) =>
      kwWrap.appendChild(el("span", "badge badge--cyan", kw))
    );
  }

  async function submitInterviewAnswer(event) {
    event.preventDefault();
    const answerText = document.getElementById("interview-answer").value.trim();
    if (answerText.length < 5) {
      showError("Please enter at least 5 characters for your interview answer.");
      return;
    }

    setLoading("interview-eval-loading", true);
    try {
      const res = await apiFetch("/api/jobs/interview", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          question_id: state.selectedQuestionId,
          answer_text: answerText,
          skills: state.currentSkills,
        },
      });

      if (!state.practicedQuestions.includes(res.question_id)) {
        state.practicedQuestions = [...state.practicedQuestions, res.question_id];
      }
      renderInterviewEvalResult(res);
      updateAllSyncedViews();
      showToast(`Interview graded: ${res.score}/100 (${res.verdict})`);
    } catch (err) {
      showError(`Interview grading failed: ${err.message}`);
    } finally {
      setLoading("interview-eval-loading", false);
    }
  }

  function renderInterviewEvalResult(res) {
    const box = document.getElementById("interview-eval-result");
    box.replaceChildren();
    box.hidden = false;

    const top = el("div", "card-head-between");
    top.appendChild(el("strong", "", `Rubric Score: ${res.score}/100`));
    top.appendChild(
      el(
        "span",
        `badge ${res.score >= 70 ? "badge--emerald" : "badge--amber"}`,
        res.verdict
      )
    );
    box.appendChild(top);

    if (Array.isArray(res.strengths) && res.strengths.length > 0) {
      box.appendChild(el("strong", "", "Strengths:"));
      const ul = el("ul", "resume-list");
      res.strengths.forEach((s) => ul.appendChild(el("li", "", s)));
      box.appendChild(ul);
    }

    if (Array.isArray(res.improvements) && res.improvements.length > 0) {
      box.appendChild(el("strong", "", "Improvements:"));
      const ul = el("ul", "resume-list");
      res.improvements.forEach((s) => ul.appendChild(el("li", "", s)));
      box.appendChild(ul);
    }

    if (res.sample_strong_answer) {
      const sample = el("div", "bullet-preview-box");
      sample.appendChild(el("strong", "", "Model Strong Answer: "));
      sample.appendChild(document.createTextNode(res.sample_strong_answer));
      box.appendChild(sample);
    }
  }

  function personalizeOutreachBody(templateBody) {
    const recipient = document.getElementById("outreach-recipient").value.trim() || "Hiring Team";
    const company = document.getElementById("outreach-company").value.trim() || "your team";
    const studentName = state.studentName || "Student Builder";
    const trackTitle = getTrackTitle(state.activeTrackId);
    const topSkills = state.currentSkills.slice(0, 3).join(", ") || "Python & Problem Solving";
    const topProject =
      (state.shippedProjects[0] && state.shippedProjects[0].title) ||
      `${trackTitle} Capstone`;

    const replacements = {
      name: studentName,
      student_name: studentName,
      recipient,
      recruiter_or_founder: recipient,
      connection: recipient,
      company,
      track: trackTitle,
      skills: topSkills,
      project: topProject,
    };

    return String(templateBody || "").replace(
      /\{\{?\s*([a-z0-9_]+)\s*\}?\}/gi,
      (_, key) => {
        const k = key.toLowerCase();
        return Object.prototype.hasOwnProperty.call(replacements, k)
          ? replacements[k]
          : k.replace(/_/g, " ");
      }
    );
  }

  function renderOutreachTemplates() {
    const container = document.getElementById("outreach-templates-list");
    if (!container) return;
    container.replaceChildren();

    const templates = (state.jobsData && state.jobsData.outreach_templates) || [];
    if (templates.length === 0) {
      container.appendChild(el("p", "card-sub", "Outreach templates will load with track data."));
      return;
    }

    templates.forEach((tpl) => {
      const card = el("div", "outreach-card");
      const head = el("div", "card-head-between");
      head.appendChild(el("strong", "", tpl.title));

      const personalized = personalizeOutreachBody(tpl.body);
      const copyBtn = el("button", "btn btn--ghost btn--sm", "Copy Message");
      copyBtn.type = "button";
      copyBtn.addEventListener("click", () => copyText(personalized, "Outreach message"));
      head.appendChild(copyBtn);

      card.appendChild(head);
      card.appendChild(el("pre", "outreach-body", personalized));
      container.appendChild(card);
    });
  }

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(`${label} copied to clipboard!`);
    } catch {
      showToast(`Ready to copy ${label}.`);
    }
  }

  // ========================================================================
  // Block 8: AI Career Agent & Action Dispatching
  // ========================================================================
  function renderAgentMessages() {
    const log = document.getElementById("agent-messages-log");
    log.replaceChildren();

    state.agentMessages.forEach((msg) => {
      const bubble = el(
        "div",
        `chat-msg ${msg.role === "user" ? "chat-msg--user" : "chat-msg--agent"}`
      );

      const meta = el("div", "chat-msg-meta");
      meta.appendChild(
        el("strong", "", msg.role === "user" ? state.studentName : "CareerOS Agent")
      );
      if (msg.role === "agent" && msg.mode) {
        const modeClass =
          msg.mode === "gemini_live" ? "badge--emerald" : "badge--indigo";
        meta.appendChild(el("span", `badge ${modeClass}`, msg.mode));
      }
      if (msg.role === "agent" && typeof msg.readiness_score === "number") {
        meta.appendChild(
          el("span", "badge badge--cyan", `Readiness: ${msg.readiness_score}%`)
        );
      }
      bubble.appendChild(meta);

      bubble.appendChild(el("p", "chat-msg-text", msg.text));

      if (Array.isArray(msg.suggested_actions) && msg.suggested_actions.length > 0) {
        const row = el("div", "agent-actions-row");
        msg.suggested_actions.forEach((act) => {
          const btn = el("button", "btn btn--secondary btn--sm", act.label);
          btn.type = "button";
          btn.addEventListener("click", () => requestAgentActionConfirmation(act, btn));
          row.appendChild(btn);
        });
        bubble.appendChild(row);
      }

      log.appendChild(bubble);
    });

    log.scrollTop = log.scrollHeight;
  }

  let pendingAgentAction = null;
  let lastAgentTriggerEl = null;

  function recordAgentAction(action) {
    const stamp = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    state.agentActionHistory = [
      `${stamp} · ${action.label} (${action.action_type})`,
      ...(state.agentActionHistory || []),
    ].slice(0, 12);
    renderAgentActionHistory();
    saveState();
  }

  function renderAgentActionHistory() {
    const list = document.getElementById("agent-action-history");
    if (!list) return;
    list.replaceChildren();
    const items = state.agentActionHistory || [];
    if (items.length === 0) {
      list.appendChild(el("li", "", "No confirmed Agent actions yet. Click an action button above to review and confirm."));
      return;
    }
    items.forEach((entry) => list.appendChild(el("li", "", entry)));
  }

  function restoreAgentFocus() {
    if (lastAgentTriggerEl && document.contains(lastAgentTriggerEl)) {
      lastAgentTriggerEl.focus();
    } else {
      const input = document.getElementById("agent-message-input");
      if (input) input.focus();
    }
    lastAgentTriggerEl = null;
  }

  function requestAgentActionConfirmation(action, triggerEl = null) {
    if (!action) return;
    const requiresConfirm = action.action_type === "switch_track" || action.action_type === "add_skill";
    if (!requiresConfirm) {
      applyAgentAction(action);
      return;
    }
    pendingAgentAction = action;
    lastAgentTriggerEl = triggerEl || document.activeElement;
    const box = document.getElementById("agent-confirm-box");
    const text = document.getElementById("agent-confirm-text");
    if (box && text) {
      text.textContent =
        action.action_type === "switch_track"
          ? `Confirm profile change: switch your active career track to "${getTrackTitle(action.payload)}"?`
          : `Confirm profile change: add "${action.payload}" to your skills list?`;
      box.hidden = false;
      const confirmBtn = document.getElementById("btn-agent-confirm");
      if (confirmBtn) confirmBtn.focus();
    }
  }

  async function applyAgentAction(action) {
    if (!action) return;
    recordAgentAction(action);
    switch (action.action_type) {
      case "switch_track":
        await activateTrack(action.payload, true);
        break;
      case "navigate_tab":
        switchTab(action.payload, true);
        break;
      case "add_skill":
        if (addSkillToState(action.payload)) {
          populateDiscoverFormFromState();
          updateAllSyncedViews();
          renderSkillGapMatrix();
          showToast(`Agent added skill: ${action.payload}`);
        } else {
          showToast(`Skill "${action.payload}" is already in your profile.`);
        }
        restoreAgentFocus();
        break;
      case "recommend_project":
        switchTab("projects", true);
        showToast(`Opened Block 4 Capstones (${action.payload || "recommended"})`);
        break;
      case "generate_outreach": {
        switchTab("jobs", true);
        const prefersReduced =
          window.matchMedia &&
          window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        document
          .getElementById("outreach-section")
          .scrollIntoView({ behavior: prefersReduced ? "auto" : "smooth" });
        showToast("Opened personalized Cold Outreach generator.");
        break;
      }
      default:
        break;
    }
  }

  async function sendAgentMessage(messageText, fromQuickBar = false) {
    const trimmed = String(messageText || "").trim();
    if (trimmed.length < 2) {
      showError("Please enter at least 2 characters to ask the AI Career Agent.");
      return;
    }

    state.agentMessages = [...state.agentMessages, { role: "user", text: trimmed }].slice(
      -MAX_AGENT_MESSAGES
    );
    renderAgentMessages();
    if (fromQuickBar) switchTab("agent", false);

    const activeTaskIds = getActiveTrackCompletedTaskIds();
    setLoading("agent-loading", true);
    try {
      const res = await apiFetch("/api/agent/chat", {
        method: "POST",
        body: {
          message: trimmed,
          track_id: state.activeTrackId,
          student_name: state.studentName,
          weekly_hours: state.weeklyHours,
          current_skills: state.currentSkills,
          verified_skills: state.verifiedSkills,
          github_proven_skills: state.githubProvenSkills,
          completed_tasks: activeTaskIds.length,
          completed_task_ids: activeTaskIds,
          evidence_tokens: state.evidenceTokens,
          shipped_projects: state.shippedProjects.map((p) => p.title),
          saved_opportunities: getSavedOpportunityIds(),
        },
      });

      state.agentMessages = [
        ...state.agentMessages,
        {
          role: "agent",
          text: res.reply,
          mode: res.mode,
          readiness_score: res.readiness_score,
          suggested_actions: res.suggested_actions || [],
        },
      ].slice(-MAX_AGENT_MESSAGES);
      renderAgentMessages();
      announce(`CareerOS Agent replied. Readiness ${res.readiness_score}%.`);
      saveState();
    } catch (err) {
      showError(`Agent chat failed: ${err.message}`);
    } finally {
      setLoading("agent-loading", false);
    }
  }

  // ========================================================================
  // Personas, Reset & Pipeline Orchestration
  // ========================================================================
  async function applyPersona(personaKey) {
    const p = PERSONAS[personaKey];
    if (!p) return;

    state.activePersona = personaKey;
    state.studentName = p.studentName;
    state.yearOfStudy = p.yearOfStudy;
    state.weeklyHours = p.weeklyHours;
    state.goalTimelineWeeks = p.goalTimelineWeeks;
    state.interests = [...p.interests];
    state.currentSkills = [...p.currentSkills];
    state.confusionNote = p.confusionNote;
    state.activeTrackId = p.activeTrackId;
    state.completedTaskIds = [...p.completedTaskIds];
    state.verifiedSkills = [...p.verifiedSkills];
    state.githubProvenSkills = [];
    state.evidenceTokens = [];
    state.shippedProjects = [...p.shippedProjects];
    state.resumeBullets = [...p.resumeBullets];
    state.opportunityStatuses = { ...p.opportunityStatuses };
    state.atsResult = null;
    state.practicedQuestions = [];
    state.agentActionHistory = [];
    state.agentMessages = createDefaultState().agentMessages;

    hideDynamicResultPanels(true);

    populateDiscoverFormFromState();
    renderAgentMessages();
    renderAgentActionHistory();
    updateAllSyncedViews();
    await runDiscover(false);
    showToast(`Loaded persona: ${p.label}`);
  }

  async function resetDemo() {
    localStorage.removeItem(STORAGE_KEY);
    state = createDefaultState();
    document.getElementById("discover-clarity-card").hidden = true;
    hideDynamicResultPanels(true);
    populateDiscoverFormFromState();
    renderAgentMessages();
    renderAgentActionHistory();
    switchTab("discover", false);
    updateAllSyncedViews();
    await loadTracksCatalog();
    await loadTrackPipelineData();
    showToast("Demo state reset to clean defaults.");
  }

  async function loadTrackPipelineData() {
    await Promise.all([
      loadRoadmap(),
      loadLearnModules(),
      loadProjects(),
      loadOpportunities(),
      loadJobsData(),
    ]);
  }

  // ========================================================================
  // Event Wiring & Bootstrap
  // ========================================================================
  function bindDiscoverAndRoadmapEvents() {
    document.getElementById("btn-dismiss-error").addEventListener("click", clearError);
    document.getElementById("btn-reset-demo").addEventListener("click", resetDemo);

    document.querySelectorAll(".btn-persona").forEach((btn) => {
      btn.addEventListener("click", () => applyPersona(btn.dataset.persona));
    });

    document.getElementById("discover-form").addEventListener("submit", (e) => {
      e.preventDefault();
      runDiscover(false);
    });

    document.getElementById("profile-interests").addEventListener("input", renderQuickInputChips);
    let skillsInputTimer = null;
    document.getElementById("profile-skills").addEventListener("input", () => {
      window.clearTimeout(skillsInputTimer);
      skillsInputTimer = window.setTimeout(() => {
        state.currentSkills = parseCsvList(document.getElementById("profile-skills").value);
        renderQuickInputChips();
        updateAllSyncedViews();
      }, 150);
    });

    document.getElementById("btn-refresh-roadmap").addEventListener("click", loadRoadmap);
    document.getElementById("learn-quiz-form").addEventListener("submit", submitSkillQuiz);
    document
      .getElementById("btn-goto-resume-from-projects")
      .addEventListener("click", () => switchTab("identity", true));
    document
      .getElementById("btn-refresh-opportunities")
      .addEventListener("click", loadOpportunities);
  }

  function bindIdentityAndJobsEvents() {
    document.getElementById("add-bullet-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("new-bullet-input");
      const val = input.value.trim();
      if (!val) return;
      state.resumeBullets = [val, ...state.resumeBullets];
      input.value = "";
      updateAllSyncedViews();
      showToast("Added bullet to resume.");
    });

    document.getElementById("btn-run-ats").addEventListener("click", runAtsAudit);
    document.getElementById("btn-copy-headline").addEventListener("click", () => {
      copyText(document.getElementById("ats-linkedin-headline").textContent, "LinkedIn headline");
    });
    document.getElementById("btn-copy-pitch").addEventListener("click", () => {
      copyText(document.getElementById("ats-elevator-pitch").textContent, "Elevator pitch");
    });
    document.getElementById("btn-export-md").addEventListener("click", exportResumeMarkdown);
    document.getElementById("btn-export-html").addEventListener("click", exportResumeHtml);

    document.getElementById("interview-question-select").addEventListener("change", (e) => {
      state.selectedQuestionId = e.target.value;
      document.getElementById("interview-eval-result").hidden = true;
      renderSelectedQuestionPreview();
      saveState();
    });

    document.getElementById("interview-form").addEventListener("submit", submitInterviewAnswer);
    document.getElementById("outreach-recipient").addEventListener("input", renderOutreachTemplates);
    document.getElementById("outreach-company").addEventListener("input", renderOutreachTemplates);
  }

  function bindAgentAndProofEvents() {
    document.getElementById("agent-chat-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("agent-message-input");
      const text = input.value;
      input.value = "";
      sendAgentMessage(text, false);
    });

    document.getElementById("quick-ask-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("quick-ask-input");
      const text = input.value;
      input.value = "";
      sendAgentMessage(text, true);
    });

    document.querySelectorAll(".agent-quick-prompt").forEach((btn) => {
      btn.addEventListener("click", () => sendAgentMessage(btn.dataset.prompt, false));
    });

    const githubForm = document.getElementById("github-analyze-form");
    if (githubForm) {
      githubForm.addEventListener("submit", (e) => {
        e.preventDefault();
        runGitHubAnalysis();
      });
    }

    const jdForm = document.getElementById("jd-match-form");
    if (jdForm) {
      jdForm.addEventListener("submit", (e) => {
        e.preventDefault();
        runJdMatch();
      });
    }

    const sampleJdBtn = document.getElementById("btn-sample-jd");
    if (sampleJdBtn) {
      sampleJdBtn.addEventListener("click", () => {
        const jdInput = document.getElementById("jd-xray-input");
        if (jdInput) {
          jdInput.value =
            "AI & Cloud Engineering Intern\nBuild Python FastAPI microservices integrated with LLMs, Gemini, and RAG pipelines. Package services in Docker, deploy on Google Cloud Run, write pytest unit tests, and collaborate using Git & CI/CD.";
        }
      });
    }

    const confirmAgentBtn = document.getElementById("btn-agent-confirm");
    const cancelAgentBtn = document.getElementById("btn-agent-cancel");
    const confirmBox = document.getElementById("agent-confirm-box");
    if (confirmAgentBtn && confirmBox) {
      confirmAgentBtn.addEventListener("click", () => {
        const actionToRun = pendingAgentAction;
        pendingAgentAction = null;
        confirmBox.hidden = true;
        if (actionToRun) applyAgentAction(actionToRun);
      });
    }
    if (cancelAgentBtn && confirmBox) {
      cancelAgentBtn.addEventListener("click", () => {
        pendingAgentAction = null;
        confirmBox.hidden = true;
        restoreAgentFocus();
        showToast("Cancelled Agent profile change.");
      });
    }
  }

  function bindEvents() {
    setupTabs();
    bindDiscoverAndRoadmapEvents();
    bindIdentityAndJobsEvents();
    bindAgentAndProofEvents();
  }

  // ========================================================================
  // Connected 8-Node Ecosystem Graph, Live GitHub Proof & JD X-Ray
  // ========================================================================
  function renderEcosystemGraph() {
    const activeTasks = getActiveTrackCompletedTaskIds();
    const nodes = [
      { id: "discover", done: Boolean(state.discoverResponse) || state.currentSkills.length > 0 },
      { id: "roadmap", done: activeTasks.length > 0 },
      { id: "learn", done: state.verifiedSkills.length > 0 },
      { id: "projects", done: state.shippedProjects.length > 0 },
      { id: "opportunities", done: getSavedOpportunityIds().length > 0 },
      { id: "identity", done: Boolean(state.atsResult) || state.resumeBullets.length > 0 },
      { id: "jobs", done: state.practicedQuestions.length > 0 },
      { id: "agent", done: state.agentMessages.length > 1 },
    ];

    let doneCount = 0;
    nodes.forEach((node) => {
      if (node.done) doneCount += 1;
      const tabBtn = document.getElementById(`tab-${node.id}`);
      if (tabBtn) tabBtn.classList.toggle("tab-btn--done", node.done);
    });

    const summary = document.getElementById("ecosystem-sync-summary");
    if (summary) {
      summary.textContent = `${doneCount}/8 stages active · ${getTrackTitle(state.activeTrackId)}`;
    }
  }

  async function runGitHubAnalysis() {
    const input = document.getElementById("github-username-input");
    const username = input ? input.value.trim() : "";
    if (!username) return;

    setLoading("github-loading", true);
    try {
      const res = await apiFetch("/api/github/analyze", {
        method: "POST",
        body: { username, track_id: state.activeTrackId },
      });
      renderGitHubResults(res);
      showToast(`Analyzed GitHub Proof-of-Work for @${res.username} (${res.proof_of_work_score}/100).`);
    } catch (err) {
      showError(`GitHub verification failed: ${err.message}`);
    } finally {
      setLoading("github-loading", false);
    }
  }

  function buildGitHubRepoCard(repo, evidenceToken) {
    const card = el("div", "mini-card");
    const projectId = `gh_${repo.name}`;
    const isImported = () => state.shippedProjects.some((p) => p.project_id === projectId);

    const head = el("div", "card-head-between");
    head.appendChild(el("strong", "", `${repo.name} (${repo.language})`));
    const statusBadge = el("span", "badge badge--emerald", "Imported to ATS Resume ✓");
    head.appendChild(statusBadge);
    card.appendChild(head);
    card.appendChild(el("p", "card-sub", repo.description));

    if (isSafeHttpUrl(repo.url)) {
      const link = el("a", "", "View Repository on GitHub");
      link.href = repo.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      card.appendChild(link);
    }

    const importBtn = el("button", "btn btn--primary btn--sm", "Import to ATS Resume");
    importBtn.type = "button";
    const syncState = () => {
      const imported = isImported();
      statusBadge.hidden = !imported;
      importBtn.textContent = imported ? "Remove from Resume" : "Import to ATS Resume";
      importBtn.className = `btn ${imported ? "btn--ghost" : "btn--primary"} btn--sm`;
    };
    syncState();

    importBtn.addEventListener("click", () => {
      const techStack =
        repo.language && normalizeSkill(repo.language) !== "multi-stack" ? [repo.language] : [];
      if (!isImported() && evidenceToken && !state.evidenceTokens.includes(evidenceToken)) {
        state.evidenceTokens = [...state.evidenceTokens, evidenceToken];
      }
      toggleShippedProject({
        project_id: projectId,
        title: `${repo.name} (GitHub)`,
        tech_stack: techStack,
        resume_bullet: repo.resume_bullet,
      });
      syncState();
    });
    card.appendChild(importBtn);
    return card;
  }

  function renderGitHubResults(res) {
    const box = document.getElementById("github-results-box");
    if (!box) return;
    box.replaceChildren();
    box.hidden = false;

    const topRow = el("div", "card-head-between");
    const badgeWrap = el("div", "pill-cloud");
    badgeWrap.appendChild(el("span", "badge badge--emerald", `Proof Score: ${res.proof_of_work_score}/100`));
    badgeWrap.appendChild(el("span", "badge badge--cyan", `${res.public_repo_count} Repos · ${res.total_stars} Stars`));
    badgeWrap.appendChild(el("span", "badge badge--indigo", `Mode: ${res.mode}`));
    topRow.appendChild(badgeWrap);

    const syncBtn = el("button", "btn btn--secondary btn--sm", "Sync Detected Skills");
    syncBtn.type = "button";
    syncBtn.addEventListener("click", () => {
      (res.detected_skills || []).forEach((sk) => {
        if (normalizeSkill(sk) === "multi-stack") return;
        addSkillToState(sk);
        if (!hasSkill(state.githubProvenSkills, sk)) {
          state.githubProvenSkills = [...state.githubProvenSkills, sk];
        }
      });
      if (res.evidence_token && !state.evidenceTokens.includes(res.evidence_token)) {
        state.evidenceTokens = [...state.evidenceTokens, res.evidence_token];
      }
      populateDiscoverFormFromState();
      updateAllSyncedViews();
      renderSkillGapMatrix();
      showToast("Synced GitHub-proven skills into your profile & resume.");
    });
    topRow.appendChild(syncBtn);
    box.appendChild(topRow);
    box.appendChild(el("p", "card-sub", res.recommendation));

    const grid = el("div", "github-repo-grid");
    (res.repos || []).forEach((repo) => {
      grid.appendChild(buildGitHubRepoCard(repo, res.evidence_token));
    });
    box.appendChild(grid);
  }

  async function runJdMatch() {
    const jdInput = document.getElementById("jd-xray-input");
    const jdText = jdInput ? jdInput.value.trim() : "";
    if (jdText.length < 20) {
      showError("Please paste at least 20 characters of a job description.");
      return;
    }

    setLoading("jd-match-loading", true);
    try {
      const res = await apiFetch("/api/jobs/jd-match", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          jd_text: jdText,
          current_skills: state.currentSkills,
          shipped_projects: state.shippedProjects.map((p) => p.title),
        },
      });
      renderJdResults(res);
      showToast(`JD X-Ray complete: ${res.match_score}% match for ${res.detected_role}.`);
    } catch (err) {
      showError(`JD X-Ray failed: ${err.message}`);
    } finally {
      setLoading("jd-match-loading", false);
    }
  }

  function appendJdKeywordsSection(box, matched, missing) {
    if (Array.isArray(matched) && matched.length > 0) {
      const matchWrap = el("div", "pill-cloud");
      matchWrap.appendChild(el("span", "badge badge--emerald", "Matched Keywords:"));
      matched.forEach((kw) => matchWrap.appendChild(el("span", "badge badge--emerald", kw)));
      box.appendChild(matchWrap);
    }

    if (Array.isArray(missing) && missing.length > 0) {
      const gapWrap = el("div", "pill-cloud");
      gapWrap.appendChild(el("span", "badge badge--amber", "Missing (click to add):"));
      missing.forEach((kw) => {
        const alreadyAdded = hasSkill(state.currentSkills, kw);
        const chip = el(
          "button",
          `btn-chip${alreadyAdded ? " is-selected" : ""}`,
          alreadyAdded ? "Added ✓" : `+ ${kw}`
        );
        chip.type = "button";
        chip.disabled = alreadyAdded;
        chip.addEventListener("click", () => {
          addSkillToState(kw);
          populateDiscoverFormFromState();
          updateAllSyncedViews();
          chip.disabled = true;
          chip.classList.add("is-selected");
          chip.textContent = "Added ✓";
          showToast(`Added ${kw} from JD gap to your skills.`);
        });
        gapWrap.appendChild(chip);
      });
      box.appendChild(gapWrap);
    }
  }

  function renderJdResults(res) {
    const box = document.getElementById("jd-match-results");
    if (!box) return;
    box.replaceChildren();
    box.hidden = false;

    const summaryRow = el("div", "pill-cloud");
    summaryRow.appendChild(el("span", "badge badge--cyan", `JD Match: ${res.match_score}%`));
    summaryRow.appendChild(el("span", "badge badge--indigo", res.detected_role));
    box.appendChild(summaryRow);

    appendJdKeywordsSection(box, res.matched_keywords, res.missing_keywords);

    if (Array.isArray(res.tailored_bullets) && res.tailored_bullets.length > 0) {
      const bulletsCard = el("div", "mini-card");
      bulletsCard.appendChild(el("strong", "", "Tailored ATS Bullets"));
      const ul = el("ul", "resume-list");
      res.tailored_bullets.forEach((b) => ul.appendChild(el("li", "", b)));
      bulletsCard.appendChild(ul);
      box.appendChild(bulletsCard);
    }

    const sprintGrid = el("div", "sprint-grid");
    (res.seven_day_sprint || []).forEach((step) => {
      const card = el("div", "mini-card");
      card.appendChild(el("span", "badge badge--emerald", `${step.window} · ${step.focus_skill}`));
      card.appendChild(el("p", "card-sub", step.action_plan));
      sprintGrid.appendChild(card);
    });
    box.appendChild(sprintGrid);

    const outreachCard = el("div", "mini-card");
    outreachCard.appendChild(el("strong", "", "Tailored JD Application DM"));
    outreachCard.appendChild(el("p", "card-sub", res.tailored_outreach));
    const copyBtn = el("button", "btn btn--secondary btn--sm", "Copy Tailored DM");
    copyBtn.type = "button";
    copyBtn.addEventListener("click", () => copyText(res.tailored_outreach, "Tailored JD DM"));
    outreachCard.appendChild(copyBtn);
    box.appendChild(outreachCard);
  }

  async function init() {
    bindEvents();
    populateDiscoverFormFromState();
    if (state.discoverResponse) renderDiscoverResults(state.discoverResponse);
    if (state.atsResult) renderAtsResults(state.atsResult);
    renderAgentMessages();
    renderAgentActionHistory();
    switchTab(state.activeTab || "discover", false);
    updateAllSyncedViews();

    await checkApiHealth();
    await loadTracksCatalog();
    await loadTrackPipelineData();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
