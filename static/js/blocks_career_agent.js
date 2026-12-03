/* ==========================================================================
   CareerOS Journey Blocks 5–8 — Opportunities, ATS Identity, Jobs & AI Agent
   ========================================================================== */
"use strict";

(() => {
  const NS = (globalThis.CareerOS = globalThis.CareerOS || {});
  const { MAX_AGENT_MESSAGES } = globalThis.CareerOSConstants;
  const {
    uniqueCaseInsensitive,
    hasSkill,
    getActiveTrackCompletedTaskIds,
    personalizeOutreachBody,
    formatResumeSkillBadge,
  } = globalThis.CareerOSLogic;

  let lastAgentTriggerEl = null;

  async function loadOpportunities() {
    const state = NS.getState();
    NS.setLoading("opportunities-loading", true);
    try {
      const skillsParam = encodeURIComponent(state.currentSkills.join(","));
      const trackParam = encodeURIComponent(state.activeTrackId);
      const data = await NS.apiFetch(`/api/opportunities?track_id=${trackParam}&skills=${skillsParam}`);
      state.opportunitiesData = data && Array.isArray(data.opportunities) ? data.opportunities : [];
      renderOpportunities();
    } catch (err) {
      NS.showError(`Opportunities error: ${err.message}`);
    } finally {
      NS.setLoading("opportunities-loading", false);
    }
  }

  function buildOpportunityStatusControl(opp) {
    const state = NS.getState();
    const selectId = `opp-status-${opp.id}`;
    const label = NS.el("label", "telemetry-label", "Track Application");
    label.setAttribute("for", selectId);

    const select = document.createElement("select");
    select.id = selectId;
    select.className = "opp-status-select";
    ["Not Tracked", "Saved", "Applied", "Interviewing"].forEach((optVal) => {
      select.appendChild(NS.el("option", "", optVal)).value = optVal;
    });
    select.value = state.opportunityStatuses[opp.id] || "Not Tracked";
    select.addEventListener("change", () => {
      if (select.value === "Not Tracked") delete state.opportunityStatuses[opp.id];
      else state.opportunityStatuses[opp.id] = select.value;
      NS.updateAllSyncedViews();
      NS.showToast(`Updated "${opp.title}" status: ${select.value}`);
    });
    return NS.el("div", "opp-status-row", null, label, select);
  }

  function buildOpportunityCard(opp) {
    const top = NS.el(
      "div",
      "stack-col",
      null,
      NS.el("div", "card-head-between", null, NS.el("h3", "card-title", opp.title), NS.el("span", "badge badge--emerald", `${opp.fit_score}% Fit`)),
      NS.el(
        "div",
        "track-meta-row",
        null,
        NS.el("span", "badge badge--indigo", opp.category),
        NS.el("span", "badge badge--amber", `Deadline: ${opp.deadline}`),
        NS.el("span", "badge badge--cyan", opp.location)
      ),
      NS.el("p", "card-sub", opp.apply_hint),
      NS.el("div", "pill-cloud", null, (opp.matched_skills || []).map((s) => NS.el("span", "badge badge--emerald", `Match: ${s}`))),
      NS.extLink(opp.url, "View Official Program Page")
    );
    return NS.el("article", "glass-card opportunity-card", null, top, buildOpportunityStatusControl(opp));
  }

  function renderOpportunities() {
    const state = NS.getState();
    const opps = state.opportunitiesData || [];
    const categories = ["All", ...uniqueCaseInsensitive(opps.map((o) => o.category))];
    if (!categories.includes(state.opportunityFilter)) state.opportunityFilter = "All";

    document.getElementById("opportunities-filter-bar").replaceChildren(
      ...categories.map((cat) =>
        NS.btnEl(`btn-chip${state.opportunityFilter === cat ? " is-selected" : ""}`, cat, () => {
          state.opportunityFilter = cat;
          renderOpportunities();
        })
      )
    );
    const filtered =
      state.opportunityFilter === "All" ? opps : opps.filter((o) => o.category === state.opportunityFilter);
    document.getElementById("opportunities-grid").replaceChildren(...filtered.map(buildOpportunityCard));
  }

  function renderBulletEditor() {
    const state = NS.getState();
    const list = document.getElementById("resume-bullets-editor-list");
    if (!list) return;
    if (state.resumeBullets.length === 0) {
      list.replaceChildren(
        NS.el("li", "bullet-editor-item", "No bullets yet. Ship a project in Block 4 or add one above.")
      );
      return;
    }
    list.replaceChildren(
      ...state.resumeBullets.map((bullet, idx) => {
        const rmBtn = NS.btnEl("btn btn--ghost btn--sm", "Remove", () => {
          state.resumeBullets = state.resumeBullets.filter((_, i) => i !== idx);
          NS.updateAllSyncedViews();
        });
        rmBtn.setAttribute("aria-label", `Remove bullet ${idx + 1}`);
        return NS.el("li", "bullet-editor-item", null, NS.el("span", "", bullet), rmBtn);
      })
    );
  }

  function renderResumePreview() {
    const state = NS.getState();
    document.getElementById("resume-preview-name").textContent = state.studentName || "Student Builder";
    document.getElementById("resume-preview-meta").textContent = `${state.yearOfStudy} · Target Track: ${NS.getTrackTitle(state.activeTrackId)}`;

    const headlineEl = document.getElementById("resume-preview-headline");
    headlineEl.hidden = !(state.atsResult && state.atsResult.linkedin_headline);
    if (!headlineEl.hidden) headlineEl.textContent = state.atsResult.linkedin_headline;

    document.getElementById("resume-preview-skills").replaceChildren(
      ...state.currentSkills.map((skill) => {
        const badge = formatResumeSkillBadge(skill, state);
        return NS.el("span", `badge ${badge.cls}`, badge.label);
      })
    );
    document.getElementById("resume-preview-projects").replaceChildren(
      ...(state.shippedProjects.length === 0
        ? [NS.el("li", "", "No shipped projects yet — mark any capstone as shipped in Block 4 to auto-sync here.")]
        : state.shippedProjects.map((p) =>
            NS.el("li", "", null, NS.el("strong", "", `${p.title}: `), p.resume_bullet || (p.tech_stack || []).join(", "))
          ))
    );
    document.getElementById("resume-preview-bullets").replaceChildren(
      ...(state.resumeBullets.length === 0
        ? [NS.el("li", "", "Add impact bullets on the left to populate.")]
        : state.resumeBullets.map((b) => NS.el("li", "", b)))
    );
  }

  async function runAtsAudit() {
    const state = NS.getState();
    NS.setLoading("ats-loading", true);
    try {
      const data = await NS.apiFetch("/api/identity/ats", {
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
      NS.updateAllSyncedViews();
      NS.showToast(`ATS Audit complete: ${data.ats_score}/100`);
    } catch (err) {
      NS.showError(`ATS Audit failed: ${err.message}`);
    } finally {
      NS.setLoading("ats-loading", false);
    }
  }

  function renderAtsResults(data) {
    if (!data) return;
    const state = NS.getState();
    document.getElementById("ats-results-card").hidden = false;
    document.getElementById("ats-score-value").textContent = `${data.ats_score}/100`;
    const atsBar = document.getElementById("ats-score-bar");
    if (atsBar) {
      atsBar.style.width = `${data.ats_score}%`;
      const atsTrack = atsBar.closest('[role="progressbar"]');
      if (atsTrack) atsTrack.setAttribute("aria-valuenow", String(data.ats_score));
    }
    document.getElementById("ats-linkedin-headline").textContent = data.linkedin_headline || "";
    document.getElementById("ats-elevator-pitch").textContent = data.elevator_pitch || "";

    document.getElementById("ats-missing-keywords").replaceChildren(
      ...(data.missing_keywords || []).map((kw) =>
        NS.btnEl("btn-chip", `+ Add ${kw}`, () => {
          if (NS.addSkillToState(kw)) {
            NS.populateDiscoverFormFromState();
            NS.updateAllSyncedViews();
            NS.showToast(`Added "${kw}" to your skills!`);
          }
        })
      )
    );
    document.getElementById("ats-bullet-reviews").replaceChildren(
      ...(data.bullet_reviews || []).map((rev) =>
        NS.el(
          "div",
          "bullet-review-card",
          null,
          NS.el("div", "card-head-between", null, NS.el("span", "badge badge--indigo", `Score: ${rev.score}/100`), NS.el("span", "badge badge--amber", rev.issue)),
          NS.el("p", "card-sub", `Original: ${rev.original}`),
          NS.el("p", "", `Suggested Rewrite: ${rev.improved}`),
          NS.btnEl("btn btn--emerald btn--sm", "Apply Rewrite to Resume", () => {
            const idx = state.resumeBullets.indexOf(rev.original);
            if (idx !== -1) state.resumeBullets[idx] = rev.improved;
            else if (!state.resumeBullets.includes(rev.improved)) state.resumeBullets = [rev.improved, ...state.resumeBullets];
            NS.updateAllSyncedViews();
            NS.showToast("Applied ATS rewrite to your resume!");
          })
        )
      )
    );
  }

  function renderJobsBreakdown(breakdown) {
    const grid = document.getElementById("jobs-readiness-breakdown");
    if (!grid) return;
    grid.replaceChildren(
      ...breakdown.segments.map((seg) => {
        const pct = Math.round((seg.value / seg.max) * 100);
        const fill = NS.el("div", "readiness-bar-fill");
        fill.style.width = `${pct}%`;
        const track = NS.el("div", "readiness-bar-track", null, fill);
        track.setAttribute("role", "progressbar");
        track.setAttribute("aria-valuemin", "0");
        track.setAttribute("aria-valuemax", "100");
        track.setAttribute("aria-valuenow", String(pct));
        track.setAttribute("aria-label", seg.label);
        return NS.el("div", "breakdown-item", null, NS.el("div", "breakdown-top", null, NS.el("span", "", seg.label), NS.el("strong", "", `${seg.value}/${seg.max}`)), track);
      })
    );
    const assumptionsEl = document.getElementById("jobs-readiness-assumptions");
    if (assumptionsEl) assumptionsEl.replaceChildren(...(breakdown.assumptions || []).map((n) => NS.el("li", "", n)));
  }

  function normalizeOutreachTemplates(rawTemplates) {
    if (Array.isArray(rawTemplates)) return rawTemplates;
    if (rawTemplates && typeof rawTemplates === "object") {
      const labelMap = { cold_dm: "Direct Cold DM", referral_note: "Warm Referral Note" };
      return Object.entries(rawTemplates).map(([key, body]) => ({
        title: labelMap[key] || key.replace(/_/g, " ").toUpperCase(),
        body: String(body || ""),
      }));
    }
    return [];
  }

  function applyJobsData(data) {
    const state = NS.getState();
    state.jobsData = {
      questions: data && Array.isArray(data.questions) ? data.questions : [],
      outreach_templates: normalizeOutreachTemplates(data ? data.outreach_templates : null),
    };
    renderInterviewQuestionSelector();
    renderOutreachTemplates();
  }

  async function loadJobsData() {
    NS.setLoading("jobs-loading", true);
    try {
      const data = await NS.apiFetch(`/api/jobs/${encodeURIComponent(NS.getState().activeTrackId)}`);
      applyJobsData(data);
    } catch (err) {
      NS.showError(`Jobs prep error: ${err.message}`);
    } finally {
      NS.setLoading("jobs-loading", false);
    }
  }

  function renderInterviewQuestionSelector() {
    const state = NS.getState();
    const select = document.getElementById("interview-question-select");
    select.replaceChildren();
    const questions = state.jobsData.questions || [];
    if (questions.length === 0) return;

    questions.forEach((q) => {
      select.appendChild(NS.el("option", "", `[${q.category}] ${q.prompt}`)).value = q.question_id;
    });
    if (!state.selectedQuestionId || !questions.some((q) => q.question_id === state.selectedQuestionId)) {
      state.selectedQuestionId = questions[0].question_id;
    }
    select.value = state.selectedQuestionId;
    renderSelectedQuestionPreview();
  }

  function renderSelectedQuestionPreview() {
    const state = NS.getState();
    const q = (state.jobsData.questions || []).find((item) => item.question_id === state.selectedQuestionId);
    if (!q) return;
    document.getElementById("interview-question-category").textContent = q.category;
    document.getElementById("interview-question-prompt").textContent = q.prompt;
    document.getElementById("interview-focus-keywords").replaceChildren(
      ...(q.focus_keywords || []).map((kw) => NS.el("span", "badge badge--cyan", kw))
    );
  }

  async function submitInterviewAnswer(event) {
    event.preventDefault();
    const state = NS.getState();
    const answerText = document.getElementById("interview-answer").value.trim();
    if (answerText.length < 5) {
      NS.showError("Please enter at least 5 characters for your interview answer.");
      return;
    }
    NS.setLoading("interview-eval-loading", true);
    try {
      const res = await NS.apiFetch("/api/jobs/interview", {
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
      NS.updateAllSyncedViews();
      NS.showToast(`Interview graded: ${res.score}/100 (${res.verdict})`);
    } catch (err) {
      NS.showError(`Interview grading failed: ${err.message}`);
    } finally {
      NS.setLoading("interview-eval-loading", false);
    }
  }

  function renderInterviewEvalResult(res) {
    const box = document.getElementById("interview-eval-result");
    box.hidden = false;
    const sections = [
      ["Strengths:", res.strengths],
      ["Improvements:", res.improvements],
    ].flatMap(([heading, items]) =>
      Array.isArray(items) && items.length > 0
        ? [NS.el("strong", "", heading), NS.el("ul", "resume-list", null, items.map((s) => NS.el("li", "", s)))]
        : []
    );
    box.replaceChildren(
      NS.el("div", "card-head-between", null, NS.el("strong", "", `Rubric Score: ${res.score}/100`), NS.el("span", `badge ${res.score >= 70 ? "badge--emerald" : "badge--amber"}`, res.verdict)),
      ...sections,
      res.sample_strong_answer && NS.el("div", "bullet-preview-box", null, NS.el("strong", "", "Model Strong Answer: "), res.sample_strong_answer)
    );
  }

  function renderOutreachTemplates() {
    const state = NS.getState();
    const container = document.getElementById("outreach-templates-list");
    if (!container) return;
    const templates = (state.jobsData && state.jobsData.outreach_templates) || [];
    if (templates.length === 0) {
      container.replaceChildren(NS.el("p", "card-sub", "Outreach templates will load with track data."));
      return;
    }

    const recipientInput = document.getElementById("outreach-recipient");
    const companyInput = document.getElementById("outreach-company");
    const outreachCtx = {
      state,
      trackCatalog: NS.getTrackCatalog(),
      trackTitle: NS.getTrackTitle(state.activeTrackId),
      recipient: recipientInput ? recipientInput.value : "",
      company: companyInput ? companyInput.value : "",
    };

    container.replaceChildren(
      ...templates.map((tpl) => {
        const personalized = personalizeOutreachBody(tpl.body, outreachCtx);
        return NS.el(
          "div",
          "outreach-card",
          null,
          NS.el("div", "card-head-between", null, NS.el("strong", "", tpl.title), NS.btnEl("btn btn--ghost btn--sm", "Copy Message", () => NS.copyText(personalized, "Outreach message"))),
          NS.el("pre", "outreach-body", personalized)
        );
      })
    );
  }

  async function runJdMatch() {
    const state = NS.getState();
    const jdInput = document.getElementById("jd-xray-input");
    const jdText = jdInput ? jdInput.value.trim() : "";
    if (jdText.length < 20) {
      NS.showError("Please paste at least 20 characters of a job description.");
      return;
    }
    NS.setLoading("jd-match-loading", true);
    try {
      const res = await NS.apiFetch("/api/jobs/jd-match", {
        method: "POST",
        body: {
          track_id: state.activeTrackId,
          jd_text: jdText,
          current_skills: state.currentSkills,
          shipped_projects: state.shippedProjects.map((p) => p.title),
        },
      });
      renderJdResults(res);
      NS.showToast(`JD X-Ray complete: ${res.match_score}% match for ${res.detected_role}.`);
    } catch (err) {
      NS.showError(`JD X-Ray failed: ${err.message}`);
    } finally {
      NS.setLoading("jd-match-loading", false);
    }
  }

  function appendJdKeywordsSection(box, matched, missing) {
    const state = NS.getState();
    if (Array.isArray(matched) && matched.length > 0) {
      box.appendChild(
        NS.el("div", "pill-cloud", null, NS.el("span", "badge badge--emerald", "Matched Keywords:"), matched.map((kw) => NS.el("span", "badge badge--emerald", kw)))
      );
    }
    if (Array.isArray(missing) && missing.length > 0) {
      const gapWrap = NS.el("div", "pill-cloud", null, NS.el("span", "badge badge--amber", "Missing (click to add):"));
      missing.forEach((kw) => {
        const alreadyAdded = hasSkill(state.currentSkills, kw);
        const chip = NS.btnEl(`btn-chip${alreadyAdded ? " is-selected" : ""}`, alreadyAdded ? "Added ✓" : `+ ${kw}`);
        chip.disabled = alreadyAdded;
        chip.addEventListener("click", () => {
          NS.addSkillToState(kw);
          NS.populateDiscoverFormFromState();
          NS.updateAllSyncedViews();
          chip.disabled = true;
          chip.classList.add("is-selected");
          chip.textContent = "Added ✓";
          NS.showToast(`Added ${kw} from JD gap to your skills.`);
        });
        gapWrap.appendChild(chip);
      });
      box.appendChild(gapWrap);
    }
  }

  function renderJdResults(res) {
    const box = document.getElementById("jd-match-results");
    if (!box) return;
    box.replaceChildren(
      NS.el("div", "pill-cloud", null, NS.el("span", "badge badge--cyan", `JD Match: ${res.match_score}%`), NS.el("span", "badge badge--indigo", res.detected_role))
    );
    box.hidden = false;
    appendJdKeywordsSection(box, res.matched_keywords, res.missing_keywords);

    if (Array.isArray(res.tailored_bullets) && res.tailored_bullets.length > 0) {
      box.appendChild(NS.el("div", "mini-card", null, NS.el("strong", "", "Tailored ATS Bullets"), NS.el("ul", "resume-list", null, res.tailored_bullets.map((b) => NS.el("li", "", b)))));
    }
    box.appendChild(
      NS.el("div", "sprint-grid", null, (res.seven_day_sprint || []).map((step) => NS.el("div", "mini-card", null, NS.el("span", "badge badge--emerald", `${step.window} · ${step.focus_skill}`), NS.el("p", "card-sub", step.action_plan))))
    );
    box.appendChild(
      NS.el("div", "mini-card", null, NS.el("strong", "", "Tailored JD Application DM"), NS.el("p", "card-sub", res.tailored_outreach), NS.btnEl("btn btn--secondary btn--sm", "Copy Tailored DM", () => NS.copyText(res.tailored_outreach, "Tailored JD DM")))
    );
  }

  function renderAgentMessages() {
    const state = NS.getState();
    const log = document.getElementById("agent-messages-log");
    log.replaceChildren(
      ...state.agentMessages.map((msg) => {
        const meta = NS.el(
          "div",
          "chat-msg-meta",
          null,
          NS.el("strong", "", msg.role === "user" ? state.studentName : "CareerOS Agent"),
          msg.role === "agent" && msg.mode && NS.el("span", `badge ${msg.mode === "gemini_live" ? "badge--emerald" : "badge--indigo"}`, msg.mode),
          msg.role === "agent" && typeof msg.readiness_score === "number" && NS.el("span", "badge badge--cyan", `Readiness: ${msg.readiness_score}%`)
        );
        const actionsRow =
          Array.isArray(msg.suggested_actions) &&
          msg.suggested_actions.length > 0 &&
          NS.el(
            "div",
            "agent-actions-row",
            null,
            msg.suggested_actions.map((act) => {
              const btn = NS.btnEl("btn btn--secondary btn--sm", act.label);
              btn.addEventListener("click", () => requestAgentActionConfirmation(act, btn));
              return btn;
            })
          );
        return NS.el("div", `chat-msg ${msg.role === "user" ? "chat-msg--user" : "chat-msg--agent"}`, null, meta, NS.el("p", "chat-msg-text", msg.text), actionsRow);
      })
    );
    log.scrollTop = log.scrollHeight;
  }

  function recordAgentAction(action) {
    const state = NS.getState();
    const stamp = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    state.agentActionHistory = [`${stamp} · ${action.label} (${action.action_type})`, ...(state.agentActionHistory || [])].slice(0, 12);
    renderAgentActionHistory();
    NS.saveState();
  }

  function renderAgentActionHistory() {
    const list = document.getElementById("agent-action-history");
    if (!list) return;
    const items = NS.getState().agentActionHistory || [];
    list.replaceChildren(
      ...(items.length === 0
        ? [NS.el("li", "", "No confirmed Agent actions yet. Click an action button above to review and confirm.")]
        : items.map((entry) => NS.el("li", "", entry)))
    );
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
    if (action.action_type !== "switch_track" && action.action_type !== "add_skill") {
      applyAgentAction(action);
      return;
    }
    NS.setPendingAgentAction(action);
    lastAgentTriggerEl = triggerEl || document.activeElement;
    const box = document.getElementById("agent-confirm-box");
    const text = document.getElementById("agent-confirm-text");
    if (box && text) {
      text.textContent =
        action.action_type === "switch_track"
          ? `Confirm profile change: switch your active career track to "${NS.getTrackTitle(action.payload)}"?`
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
        await NS.activateTrack(action.payload, true);
        break;
      case "navigate_tab":
        NS.switchTab(action.payload, true);
        break;
      case "add_skill":
        if (NS.addSkillToState(action.payload)) {
          NS.populateDiscoverFormFromState();
          NS.updateAllSyncedViews();
          NS.renderSkillGapMatrix();
          NS.showToast(`Agent added skill: ${action.payload}`);
        } else {
          NS.showToast(`Skill "${action.payload}" is already in your profile.`);
        }
        restoreAgentFocus();
        break;
      case "recommend_project":
        NS.switchTab("projects", true);
        NS.showToast(`Opened Block 4 Capstones (${action.payload || "recommended"})`);
        break;
      case "generate_outreach": {
        NS.switchTab("jobs", true);
        const prefersReduced =
          window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        document.getElementById("outreach-section").scrollIntoView({ behavior: prefersReduced ? "auto" : "smooth" });
        NS.showToast("Opened personalized Cold Outreach generator.");
        break;
      }
      default:
        break;
    }
  }

  async function sendAgentMessage(messageText, fromQuickBar = false) {
    const state = NS.getState();
    const trimmed = String(messageText || "").trim();
    if (trimmed.length < 2) {
      NS.showError("Please enter at least 2 characters to ask the AI Career Agent.");
      return;
    }
    state.agentMessages = [...state.agentMessages, { role: "user", text: trimmed }].slice(-MAX_AGENT_MESSAGES);
    renderAgentMessages();
    if (fromQuickBar) NS.switchTab("agent", false);

    const activeTaskIds = getActiveTrackCompletedTaskIds(state);
    NS.setLoading("agent-loading", true);
    try {
      const res = await NS.apiFetch("/api/agent/chat", {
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
          saved_opportunities: NS.getSavedOpportunityIds(),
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
      NS.announce(`CareerOS Agent replied. Readiness ${res.readiness_score}%.`);
      NS.saveState();
    } catch (err) {
      NS.showError(`Agent chat failed: ${err.message}`);
    } finally {
      NS.setLoading("agent-loading", false);
    }
  }

  Object.assign(NS, {
    loadOpportunities, buildOpportunityStatusControl, buildOpportunityCard, renderOpportunities,
    renderBulletEditor, renderResumePreview, runAtsAudit, renderAtsResults,
    renderJobsBreakdown, normalizeOutreachTemplates, applyJobsData, loadJobsData,
    renderInterviewQuestionSelector, renderSelectedQuestionPreview, submitInterviewAnswer,
    renderInterviewEvalResult, renderOutreachTemplates, runJdMatch, appendJdKeywordsSection,
    renderJdResults, renderAgentMessages, recordAgentAction, renderAgentActionHistory,
    restoreAgentFocus, requestAgentActionConfirmation, applyAgentAction, sendAgentMessage,
  });
})();
