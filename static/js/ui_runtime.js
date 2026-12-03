/* ==========================================================================
   CareerOS UI Runtime — State Helpers, DOM Utilities, Tabs & Telemetry
   ========================================================================== */
"use strict";

(() => {
  const NS = (globalThis.CareerOS = globalThis.CareerOS || {});
  const {
    STORAGE_KEY,
    FETCH_TIMEOUT_MS,
    TAB_ORDER,
    MAX_AGENT_MESSAGES,
    DEFAULT_TRACK_META,
    createDefaultState,
  } = globalThis.CareerOSConstants;
  const {
    uniqueCaseInsensitive,
    hasSkill,
    normalizeSkill,
    getActiveTrackCompletedTaskIds,
    computeReadinessBreakdown,
    isSafeHttpUrl,
    validateImportedWorkspaceState,
  } = globalThis.CareerOSLogic;

  function loadState() {
    const base = createDefaultState();
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return base;
      return validateImportedWorkspaceState(
        JSON.parse(raw),
        createDefaultState,
        DEFAULT_TRACK_META
      );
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
    const state = NS.getState();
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
    const state = NS.getState();
    return Object.entries(state.opportunityStatuses || {})
      .filter(([, status]) => status && status !== "Not Tracked")
      .map(([id]) => id);
  }

  function parseCsvList(raw) {
    return uniqueCaseInsensitive(String(raw || "").split(","));
  }

  function addSkillToState(skillName) {
    const state = NS.getState();
    const cleaned = String(skillName || "").trim();
    if (!cleaned || normalizeSkill(cleaned) === "multi-stack") return false;
    if (!hasSkill(state.currentSkills, cleaned)) {
      state.currentSkills = [...state.currentSkills, cleaned];
      return true;
    }
    return false;
  }

  function getTrackTitle(trackId) {
    const catalog = NS.getTrackCatalog();
    return (
      (catalog[trackId] && catalog[trackId].title) ||
      (DEFAULT_TRACK_META[trackId] && DEFAULT_TRACK_META[trackId].title) ||
      trackId
    );
  }

  function trackBadge(trackId) {
    return el("span", "badge badge--indigo", getTrackTitle(trackId));
  }

  function el(tag, className, text, ...children) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    children.flat().forEach((child) => {
      if (child !== null && child !== undefined && child !== false) {
        node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
      }
    });
    return node;
  }

  function btnEl(className, text, onClick) {
    const button = el("button", className, text);
    button.type = "button";
    if (onClick) button.addEventListener("click", onClick);
    return button;
  }

  function extLink(url, text) {
    if (!isSafeHttpUrl(url)) return null;
    const link = el("a", "", text || url);
    link.href = url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return link;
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
      if (options.body) config.body = JSON.stringify(options.body);
      const res = await fetch(url, config);
      const contentType = res.headers.get("content-type") || "";
      const data = contentType.includes("application/json")
        ? await res.json()
        : { message: await res.text() };
      if (!res.ok) {
        const detail =
          (data && (data.detail || data.message || data.error)) ||
          `Request failed (${res.status})`;
        throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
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

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(`${label} copied to clipboard!`);
    } catch {
      showToast(`Ready to copy ${label}.`);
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
    if (typeof NS.setPendingAgentAction === "function") NS.setPendingAgentAction(null);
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

  function updateAllSyncedViews() {
    const state = NS.getState();
    const breakdown = computeReadinessBreakdown(state, NS.getTrackCatalog());
    const pct = breakdown.total;
    const activeTasks = getActiveTrackCompletedTaskIds(state);

    document.getElementById("header-student-name").textContent = state.studentName || "Student Builder";
    document.getElementById("header-student-year").textContent = state.yearOfStudy || "3rd Year B.Tech";
    document.getElementById("header-active-track").textContent = getTrackTitle(state.activeTrackId);

    const ring = document.getElementById("header-readiness-ring");
    if (ring) {
      ring.style.strokeDashoffset = String(138.23 - (pct / 100) * 138.23);
      ring.style.stroke = pct >= 75 ? "#10B981" : pct >= 45 ? "#38BDF8" : "#818CF8";
    }
    document.getElementById("header-readiness-pct").textContent = `${pct}%`;

    const bar = document.getElementById("header-readiness-bar");
    if (bar) bar.style.width = `${pct}%`;
    const pb = document.getElementById("header-readiness-progressbar");
    if (pb) pb.setAttribute("aria-valuenow", String(pct));

    document.getElementById("header-readiness-tier").textContent = breakdown.tier;
    document.getElementById("header-skills-verified").textContent = String(state.verifiedSkills.length);
    document.getElementById("header-skills-total").textContent = `${state.currentSkills.length} total skills`;
    document.getElementById("header-projects-shipped").textContent = String(state.shippedProjects.length);
    document.getElementById("header-tasks-done").textContent = `${activeTasks.length} roadmap tasks`;

    document.querySelectorAll(".btn-persona").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.persona === state.activePersona);
    });

    if (typeof NS.renderResumePreview === "function") NS.renderResumePreview();
    if (typeof NS.renderBulletEditor === "function") NS.renderBulletEditor();
    if (typeof NS.renderJobsBreakdown === "function") NS.renderJobsBreakdown(breakdown);
    if (typeof NS.renderOutreachTemplates === "function") NS.renderOutreachTemplates();

    document.getElementById("agent-ctx-track").textContent = `Track: ${getTrackTitle(state.activeTrackId)}`;
    document.getElementById("agent-ctx-skills").textContent = `Skills: ${state.currentSkills.length} (${state.verifiedSkills.length} verified)`;
    document.getElementById("agent-ctx-tasks").textContent = `Tasks Done: ${activeTasks.length}`;
    document.getElementById("agent-ctx-projects").textContent = `Shipped: ${state.shippedProjects.length}`;
    document.getElementById("agent-ctx-opps").textContent = `Saved Opps: ${getSavedOpportunityIds().length}`;

    renderEcosystemGraph();
    saveState();
  }

  function resolveTabId(raw) {
    const val = String(raw || "").trim().toLowerCase();
    if (TAB_ORDER.includes(val)) return val;
    if (val.includes("discover") || val === "1") return "discover";
    if (val.includes("roadmap") || val === "2") return "roadmap";
    if (val.includes("learn") || val.includes("upskill") || val === "3") return "learn";
    if (val.includes("project") || val === "4" || val.includes("build")) return "projects";
    if (val.includes("opportun") || val === "5") return "opportunities";
    if (val.includes("identity") || val.includes("resume") || val === "6") return "identity";
    if (val.includes("job") || val.includes("intern") || val === "7") return "jobs";
    if (val.includes("agent") || val.includes("chat") || val === "8") return "agent";
    return "discover";
  }

  function switchTab(tabId, focusTab = false) {
    const state = NS.getState();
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
      if (panel) panel.hidden = !isSelected;
    });

    renderEcosystemGraph();
    saveState();
  }

  function setupTabs() {
    const tablist = document.getElementById("journey-tablist");
    if (!tablist) return;

    tablist.addEventListener("click", (event) => {
      const btn = event.target.closest('[role="tab"]');
      if (btn) switchTab(btn.dataset.tab, false);
    });

    tablist.addEventListener("keydown", (event) => {
      const current = event.target.closest('[role="tab"]');
      if (!current) return;
      const idx = TAB_ORDER.indexOf(current.dataset.tab);
      if (idx === -1) return;
      let nextIdx = null;
      if (event.key === "ArrowRight") nextIdx = (idx + 1) % TAB_ORDER.length;
      else if (event.key === "ArrowLeft") nextIdx = (idx - 1 + TAB_ORDER.length) % TAB_ORDER.length;
      else if (event.key === "Home") nextIdx = 0;
      else if (event.key === "End") nextIdx = TAB_ORDER.length - 1;
      if (nextIdx !== null) {
        event.preventDefault();
        switchTab(TAB_ORDER[nextIdx], true);
      }
    });
  }

  async function checkApiHealth() {
    const pill = document.getElementById("api-health-pill");
    const text = document.getElementById("api-health-text");
    try {
      const data = await apiFetch("/api/health");
      if (pill) {
        pill.classList.remove("health-pill--err");
        pill.classList.add("health-pill--ok");
      }
      if (text) text.textContent = data && data.gemini_configured ? "API + Gemini Live" : "API Ready";
    } catch {
      if (pill) {
        pill.classList.remove("health-pill--ok");
        pill.classList.add("health-pill--err");
      }
      if (text) text.textContent = "API Offline";
    }
  }

  async function loadTracksCatalog() {
    const state = NS.getState();
    try {
      const data = await apiFetch("/api/tracks");
      const list = Array.isArray(data) ? data : data && Array.isArray(data.tracks) ? data.tracks : [];
      if (list.length > 0) {
        const nextMap = {};
        list.forEach((t) => {
          if (t && t.track_id) nextMap[t.track_id] = t;
        });
        NS.setTrackCatalog({ ...DEFAULT_TRACK_META, ...nextMap });
        if (!state.discoverResponse && typeof NS.renderCatalogPreviewCards === "function") {
          NS.renderCatalogPreviewCards(list);
        }
      }
    } catch {
      if (!state.discoverResponse && typeof NS.renderCatalogPreviewCards === "function") {
        const fallbackList = Object.entries(DEFAULT_TRACK_META).map(([track_id, meta]) => ({
          track_id,
          ...meta,
        }));
        NS.renderCatalogPreviewCards(fallbackList);
      }
    }
    updateAllSyncedViews();
  }

  function renderEcosystemGraph() {
    const state = NS.getState();
    const activeTasks = getActiveTrackCompletedTaskIds(state);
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

  Object.assign(NS, {
    loadState,
    saveState,
    getSavedOpportunityIds,
    parseCsvList,
    addSkillToState,
    getTrackTitle,
    trackBadge,
    el,
    btnEl,
    extLink,
    announce,
    showToast,
    showError,
    clearError,
    setLoading,
    apiFetch,
    copyText,
    hideDynamicResultPanels,
    updateAllSyncedViews,
    resolveTabId,
    switchTab,
    setupTabs,
    checkApiHealth,
    loadTracksCatalog,
    renderEcosystemGraph,
  });
})();
