/* ==========================================================================
   CareerOS Application Coordinator — Shared State, Pipeline Sync & Events
   ========================================================================== */
"use strict";

(() => {
  const NS = (globalThis.CareerOS = globalThis.CareerOS || {});
  const { STORAGE_KEY, DEFAULT_TRACK_META, PERSONAS, createDefaultState } = globalThis.CareerOSConstants;
  const ExportTools = globalThis.CareerOSExport;

  let state = NS.loadState();
  let trackCatalog = { ...DEFAULT_TRACK_META };
  let pendingAgentAction = null;

  Object.assign(NS, {
    getState: () => state,
    setState: (nextState) => (state = nextState),
    getTrackCatalog: () => trackCatalog,
    setTrackCatalog: (nextCatalog) => (trackCatalog = nextCatalog),
    getPendingAgentAction: () => pendingAgentAction,
    setPendingAgentAction: (nextAction) => (pendingAgentAction = nextAction),
  });

  function on(id, eventName, handler) {
    const node = document.getElementById(id);
    if (node) node.addEventListener(eventName, handler);
  }

  async function applyPersona(personaKey) {
    const p = PERSONAS[personaKey];
    if (!p) return;

    Object.assign(state, {
      activePersona: personaKey,
      studentName: p.studentName,
      yearOfStudy: p.yearOfStudy,
      weeklyHours: p.weeklyHours,
      goalTimelineWeeks: p.goalTimelineWeeks,
      interests: [...p.interests],
      currentSkills: [...p.currentSkills],
      confusionNote: p.confusionNote,
      activeTrackId: p.activeTrackId,
      completedTaskIds: [...p.completedTaskIds],
      verifiedSkills: [...p.verifiedSkills],
      githubProvenSkills: [],
      evidenceTokens: [],
      shippedProjects: [...p.shippedProjects],
      resumeBullets: [...p.resumeBullets],
      opportunityStatuses: { ...p.opportunityStatuses },
      atsResult: null,
      practicedQuestions: [],
      agentActionHistory: [],
      agentMessages: createDefaultState().agentMessages,
    });

    NS.hideDynamicResultPanels(true);
    NS.populateDiscoverFormFromState();
    NS.renderAgentMessages();
    NS.renderAgentActionHistory();
    NS.updateAllSyncedViews();
    await NS.runDiscover(false);
    NS.showToast(`Loaded persona: ${p.label}`);
  }

  async function resetDemo() {
    localStorage.removeItem(STORAGE_KEY);
    state = createDefaultState();
    document.getElementById("discover-clarity-card").hidden = true;
    NS.hideDynamicResultPanels(true);
    NS.populateDiscoverFormFromState();
    NS.renderAgentMessages();
    NS.renderAgentActionHistory();
    NS.switchTab("discover", false);
    NS.updateAllSyncedViews();
    await NS.loadTracksCatalog();
    await loadTrackPipelineData();
    NS.showToast("Demo state reset to clean defaults.");
  }

  function applyWorkspaceSyncPayload(data) {
    if (data.roadmap) {
      state.roadmapData = data.roadmap;
      NS.renderRoadmap(data.roadmap);
    }
    const rawModules = Array.isArray(data.learn_modules)
      ? data.learn_modules
      : data.learn && Array.isArray(data.learn.modules)
        ? data.learn.modules
        : Array.isArray(data.modules)
          ? data.modules
          : [];
    NS.applyLearnModules(rawModules);

    const rawProjects = Array.isArray(data.projects)
      ? data.projects
      : data.projects && Array.isArray(data.projects.projects)
        ? data.projects.projects
        : [];
    state.projectsData = rawProjects;
    NS.renderProjects();

    const rawOpps = Array.isArray(data.opportunities)
      ? data.opportunities
      : data.opportunities && Array.isArray(data.opportunities.opportunities)
        ? data.opportunities.opportunities
        : [];
    state.opportunitiesData = rawOpps;
    NS.renderOpportunities();

    NS.applyJobsData(data.jobs || data.jobs_prep || {});
    NS.updateAllSyncedViews();
  }

  async function loadTrackPipelineData() {
    const loaders = ["roadmap-loading", "learn-loading", "projects-loading", "opportunities-loading", "jobs-loading"];
    loaders.forEach((id) => NS.setLoading(id, true));
    try {
      const data = await NS.apiFetch("/api/workspace/sync", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          current_skills: state.currentSkills,
          weekly_hours: state.weeklyHours,
          completed_task_ids: state.completedTaskIds,
        },
      });
      applyWorkspaceSyncPayload(data || {});
    } catch {
      await Promise.all([NS.loadRoadmap(), NS.loadLearnModules(), NS.loadProjects(), NS.loadOpportunities(), NS.loadJobsData()]);
    } finally {
      loaders.forEach((id) => NS.setLoading(id, false));
    }
  }

  function bindWorkspacePortabilityEvents() {
    on("btn-export-workspace", "click", () => {
      ExportTools.exportWorkspaceJson(state);
      NS.showToast("Exported careeros-workspace.json");
    });

    const importInput = document.getElementById("workspace-import-input");
    if (!importInput) return;
    on("btn-import-workspace", "click", () => importInput.click());
    importInput.addEventListener("change", () => {
      const file = importInput.files && importInput.files[0];
      importInput.value = "";
      if (!file) return;
      ExportTools.importWorkspaceJsonFile(
        file,
        async (importedState) => {
          state = importedState;
          NS.hideDynamicResultPanels(false);
          NS.populateDiscoverFormFromState();
          if (state.discoverResponse) NS.renderDiscoverResults(state.discoverResponse);
          if (state.atsResult) NS.renderAtsResults(state.atsResult);
          NS.renderAgentMessages();
          NS.renderAgentActionHistory();
          NS.switchTab(state.activeTab || "discover", false);
          NS.updateAllSyncedViews();
          await loadTrackPipelineData();
          NS.showToast("Imported workspace JSON backup!");
        },
        (err) => NS.showError(`Workspace import failed: ${err.message}`)
      );
    });
  }

  function bindDiscoverAndRoadmapEvents() {
    on("btn-dismiss-error", "click", NS.clearError);
    on("btn-reset-demo", "click", resetDemo);
    document.querySelectorAll(".btn-persona").forEach((btn) => {
      btn.addEventListener("click", () => applyPersona(btn.dataset.persona));
    });
    on("discover-form", "submit", (e) => {
      e.preventDefault();
      NS.runDiscover(false);
    });
    on("profile-interests", "input", NS.renderQuickInputChips);

    let skillsInputTimer = null;
    on("profile-skills", "input", () => {
      window.clearTimeout(skillsInputTimer);
      skillsInputTimer = window.setTimeout(() => {
        state.currentSkills = NS.parseCsvList(document.getElementById("profile-skills").value);
        NS.renderQuickInputChips();
        NS.updateAllSyncedViews();
      }, 150);
    });

    on("btn-refresh-roadmap", "click", NS.loadRoadmap);
    on("learn-quiz-form", "submit", NS.submitSkillQuiz);
    on("btn-goto-resume-from-projects", "click", () => NS.switchTab("identity", true));
    on("btn-refresh-opportunities", "click", NS.loadOpportunities);
  }

  function bindIdentityAndJobsEvents() {
    on("add-bullet-form", "submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("new-bullet-input");
      const val = input.value.trim();
      if (!val) return;
      state.resumeBullets = [val, ...state.resumeBullets];
      input.value = "";
      NS.updateAllSyncedViews();
      NS.showToast("Added bullet to resume.");
    });

    on("btn-run-ats", "click", NS.runAtsAudit);
    on("btn-copy-headline", "click", () =>
      NS.copyText(document.getElementById("ats-linkedin-headline").textContent, "LinkedIn headline")
    );
    on("btn-copy-pitch", "click", () =>
      NS.copyText(document.getElementById("ats-elevator-pitch").textContent, "Elevator pitch")
    );
    on("btn-export-md", "click", () => {
      ExportTools.exportResumeMarkdown(state, NS.getTrackTitle(state.activeTrackId));
      NS.showToast("Exported careeros-resume.md");
    });
    on("btn-export-html", "click", () => {
      ExportTools.exportResumeHtml(state, NS.getTrackTitle(state.activeTrackId));
      NS.showToast("Exported careeros-resume.html");
    });

    on("interview-question-select", "change", (e) => {
      state.selectedQuestionId = e.target.value;
      document.getElementById("interview-eval-result").hidden = true;
      NS.renderSelectedQuestionPreview();
      NS.saveState();
    });
    on("interview-form", "submit", NS.submitInterviewAnswer);
    on("outreach-recipient", "input", NS.renderOutreachTemplates);
    on("outreach-company", "input", NS.renderOutreachTemplates);
  }

  function bindAgentAndProofEvents() {
    on("agent-chat-form", "submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("agent-message-input");
      const text = input.value;
      input.value = "";
      NS.sendAgentMessage(text, false);
    });
    on("quick-ask-form", "submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("quick-ask-input");
      const text = input.value;
      input.value = "";
      NS.sendAgentMessage(text, true);
    });
    document.querySelectorAll(".agent-quick-prompt").forEach((btn) => {
      btn.addEventListener("click", () => NS.sendAgentMessage(btn.dataset.prompt, false));
    });
    on("github-analyze-form", "submit", (e) => {
      e.preventDefault();
      NS.runGitHubAnalysis();
    });
    on("jd-match-form", "submit", (e) => {
      e.preventDefault();
      NS.runJdMatch();
    });
    on("btn-sample-jd", "click", () => {
      const jdInput = document.getElementById("jd-xray-input");
      if (jdInput) {
        jdInput.value =
          "AI & Cloud Engineering Intern\nBuild Python FastAPI microservices integrated with LLMs, Gemini, and RAG pipelines. Package services in Docker, deploy on Google Cloud Run, write pytest unit tests, and collaborate using Git & CI/CD.";
      }
    });

    const confirmBox = document.getElementById("agent-confirm-box");
    on("btn-agent-confirm", "click", () => {
      const actionToRun = pendingAgentAction;
      pendingAgentAction = null;
      if (confirmBox) confirmBox.hidden = true;
      if (actionToRun) NS.applyAgentAction(actionToRun);
    });
    on("btn-agent-cancel", "click", () => {
      pendingAgentAction = null;
      if (confirmBox) confirmBox.hidden = true;
      NS.restoreAgentFocus();
      NS.showToast("Cancelled Agent profile change.");
    });
  }

  function bindEvents() {
    NS.setupTabs();
    bindWorkspacePortabilityEvents();
    bindDiscoverAndRoadmapEvents();
    bindIdentityAndJobsEvents();
    bindAgentAndProofEvents();
  }

  async function init() {
    bindEvents();
    NS.populateDiscoverFormFromState();
    if (state.discoverResponse) NS.renderDiscoverResults(state.discoverResponse);
    if (state.atsResult) NS.renderAtsResults(state.atsResult);
    NS.renderAgentMessages();
    NS.renderAgentActionHistory();
    NS.switchTab(state.activeTab || "discover", false);
    NS.updateAllSyncedViews();

    await NS.checkApiHealth();
    await NS.loadTracksCatalog();
    await loadTrackPipelineData();
  }

  Object.assign(NS, { applyPersona, resetDemo, applyWorkspaceSyncPayload, loadTrackPipelineData });
  document.addEventListener("DOMContentLoaded", init);
})();
