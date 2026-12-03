/* ==========================================================================
   CareerOS Journey Blocks 1–4 — Discover, Roadmap, Learn & GitHub Proof
   ========================================================================== */
"use strict";

(() => {
  const NS = (globalThis.CareerOS = globalThis.CareerOS || {});
  const { DEFAULT_TRACK_META, SUGGESTED_INTERESTS, SUGGESTED_SKILLS } = globalThis.CareerOSConstants;
  const { hasSkill, normalizeSkill, skillMatches, getActiveTrackCompletedTaskIds } =
    globalThis.CareerOSLogic;

  function populateDiscoverFormFromState() {
    const state = NS.getState();
    document.getElementById("profile-name").value = state.studentName || "";
    document.getElementById("profile-year").value = state.yearOfStudy || "3rd Year B.Tech";
    document.getElementById("profile-hours").value = String(state.weeklyHours || 12);
    document.getElementById("profile-timeline").value = String(state.goalTimelineWeeks || 12);
    document.getElementById("profile-interests").value = state.interests.join(", ");
    document.getElementById("profile-skills").value = state.currentSkills.join(", ");
    document.getElementById("profile-confusion").value = state.confusionNote || "";
    renderQuickInputChips();
  }

  function renderChipGroup(rowId, suggestions, currentList, onSelect) {
    document.getElementById(rowId).replaceChildren(
      ...suggestions.map((item) =>
        NS.btnEl(`btn-chip${hasSkill(currentList, item) ? " is-selected" : ""}`, `+ ${item}`, () => onSelect(item))
      )
    );
  }

  function renderQuickInputChips() {
    const state = NS.getState();
    const interestsInput = document.getElementById("profile-interests");
    const skillsInput = document.getElementById("profile-skills");
    const addCsvItem = (input, key, item) => {
      const list = NS.parseCsvList(input.value);
      if (!hasSkill(list, item)) list.push(item);
      input.value = list.join(", ");
      state[key] = list;
      renderQuickInputChips();
    };
    renderChipGroup("interest-quick-pills", SUGGESTED_INTERESTS, NS.parseCsvList(interestsInput.value), (item) => {
      addCsvItem(interestsInput, "interests", item);
      NS.saveState();
    });
    renderChipGroup("skill-quick-pills", SUGGESTED_SKILLS, NS.parseCsvList(skillsInput.value), (item) => {
      addCsvItem(skillsInput, "currentSkills", item);
      NS.updateAllSyncedViews();
    });
  }

  function buildTrackActionRow(trackId, isCurrent, activeLabel) {
    return NS.el(
      "div",
      "form-actions",
      null,
      NS.btnEl(`btn ${isCurrent ? "btn--emerald" : "btn--primary"} btn--sm`, isCurrent ? activeLabel : "Activate Track", () =>
        activateTrack(trackId, true)
      )
    );
  }

  function buildCatalogTrackCard(t) {
    const isCurrent = t.track_id === NS.getState().activeTrackId;
    const head = NS.el(
      "div",
      "track-rec-head",
      null,
      NS.el("div", "", null, NS.el("h3", "card-title", t.title || NS.getTrackTitle(t.track_id)), NS.el("p", "card-sub", t.tagline || "")),
      isCurrent && NS.el("span", "badge badge--emerald", "Active Track")
    );
    const meta = NS.el(
      "div",
      "track-meta-row",
      null,
      t.avg_india_fresher_lpa && NS.el("span", "badge badge--cyan", `Avg Fresher: ${t.avg_india_fresher_lpa}`),
      t.demand_signal && NS.el("span", "badge badge--indigo", t.demand_signal)
    );
    const skills = Array.isArray(t.core_skills) ? t.core_skills : [];
    const cloud = skills.length > 0 && NS.el("div", "pill-cloud", null, skills.map((s) => NS.el("span", "badge badge--cyan", s)));
    return NS.el(
      "article",
      `glass-card track-rec-card${isCurrent ? " is-active-track" : ""}`,
      null,
      head,
      meta.childNodes.length > 0 && meta,
      cloud,
      buildTrackActionRow(t.track_id, isCurrent, "Active — Open Roadmap")
    );
  }

  function renderCatalogPreviewCards(tracks) {
    const container = document.getElementById("discover-tracks-list");
    const secWrap = document.getElementById("discover-secondary-section");
    const secGrid = document.getElementById("discover-secondary-grid");
    container.replaceChildren();
    if (secGrid) secGrid.replaceChildren();
    tracks.forEach((t, idx) => {
      const card = buildCatalogTrackCard(t);
      if (idx === 0 || !secGrid) container.appendChild(card);
      else secGrid.appendChild(card);
    });
    if (secWrap) secWrap.hidden = tracks.length <= 1;
  }

  function buildDiscoverRecCard(rec) {
    const isCurrent = rec.track_id === NS.getState().activeTrackId;
    const bd = rec.score_breakdown;
    const bdRow = bd && Object.keys(bd).length > 0 && NS.el(
      "div",
      "fit-breakdown-row",
      null,
      NS.el("span", "badge badge--cyan", `Skills: +${bd.skill_alignment ?? 0}/45`),
      NS.el("span", "badge badge--indigo", `Interests: +${bd.interest_alignment ?? 0}/45`),
      NS.el("span", "badge badge--emerald", `Baseline: +${bd.baseline ?? 0}`)
    );
    const skillsWrap = NS.el(
      "div",
      "pill-cloud",
      null,
      (rec.matched_skills || []).map((s) => NS.el("span", "badge badge--emerald", `Matched: ${s}`)),
      (rec.missing_core_skills || []).map((s) => NS.el("span", "badge badge--amber", `Gap: ${s}`))
    );
    return NS.el(
      "article",
      `glass-card track-rec-card${isCurrent ? " is-active-track" : ""}`,
      null,
      NS.el("div", "track-rec-head", null, NS.el("div", "", null, NS.el("h3", "card-title", rec.title), NS.el("p", "card-sub", rec.tagline)), NS.el("span", "badge badge--cyan", `${rec.match_score}% Match`)),
      NS.el("div", "track-meta-row", null, NS.el("span", "badge badge--indigo", `Fresher: ${rec.avg_india_fresher_lpa}`), NS.el("span", "badge badge--emerald", rec.demand_signal)),
      bdRow,
      rec.why_it_fits && NS.el("p", "track-why", rec.why_it_fits),
      skillsWrap,
      buildTrackActionRow(rec.track_id, isCurrent, "Active Track — View Roadmap")
    );
  }

  function renderDiscoverResults(data) {
    const clarityCard = document.getElementById("discover-clarity-card");
    const clarityAssumption = document.getElementById("discover-clarity-assumption");
    const container = document.getElementById("discover-tracks-list");
    const secWrap = document.getElementById("discover-secondary-section");
    const secGrid = document.getElementById("discover-secondary-grid");
    const recs = data && Array.isArray(data.recommendations) ? data.recommendations : [];

    if (data && data.clarity_summary) {
      clarityCard.hidden = false;
      document.getElementById("discover-clarity-summary").textContent = data.clarity_summary;
      document.getElementById("discover-recommended-pill").textContent = `Top Fit: ${NS.getTrackTitle(data.recommended_track)}`;
      if (clarityAssumption) clarityAssumption.textContent = (recs[0] && recs[0].assumptions_note) || "";
    } else {
      clarityCard.hidden = true;
    }

    container.replaceChildren();
    if (secGrid) secGrid.replaceChildren();
    recs.forEach((rec, idx) => {
      const card = buildDiscoverRecCard(rec);
      if (idx === 0 || !secGrid) container.appendChild(card);
      else secGrid.appendChild(card);
    });
    if (secWrap) secWrap.hidden = recs.length <= 1;
  }

  async function runDiscover(navigateAfter = false) {
    const state = NS.getState();
    const name = document.getElementById("profile-name").value.trim() || "Student Builder";
    const year = document.getElementById("profile-year").value;
    const weeklyHours = Math.min(60, Math.max(2, Number(document.getElementById("profile-hours").value) || 12));
    const goalWeeks = Math.min(52, Math.max(4, Number(document.getElementById("profile-timeline").value) || 12));
    const interests = NS.parseCsvList(document.getElementById("profile-interests").value);
    const currentSkills = NS.parseCsvList(document.getElementById("profile-skills").value);
    const confusionNote = document.getElementById("profile-confusion").value.trim();

    Object.assign(state, { studentName: name, yearOfStudy: year, weeklyHours, goalTimelineWeeks: goalWeeks, interests, currentSkills, confusionNote });
    NS.updateAllSyncedViews();
    NS.setLoading("discover-loading", true);
    try {
      const res = await NS.apiFetch("/api/discover", {
        method: "POST",
        body: { name, year_of_study: year, interests, current_skills: currentSkills, weekly_hours: weeklyHours, goal_timeline_weeks: goalWeeks, career_confusion_note: confusionNote },
      });
      state.discovered = true;
      state.discoverResponse = res;
      if (res && res.recommended_track && !navigateAfter) state.activeTrackId = res.recommended_track;
      renderDiscoverResults(res);
      NS.updateAllSyncedViews();
      await NS.loadTrackPipelineData();
      NS.showToast(`Discovery complete! Top match: ${NS.getTrackTitle(res.recommended_track)}`);
    } catch (err) {
      NS.showError(`Discover failed: ${err.message}`);
    } finally {
      NS.setLoading("discover-loading", false);
    }
  }

  async function activateTrack(trackId, goToRoadmap = false) {
    const state = NS.getState();
    if (state.activeTrackId !== trackId) {
      state.atsResult = null;
      NS.hideDynamicResultPanels(false);
    }
    state.activeTrackId = trackId;
    if (state.discoverResponse) renderDiscoverResults(state.discoverResponse);
    else renderCatalogPreviewCards(Object.entries(NS.getTrackCatalog()).map(([id, meta]) => ({ track_id: id, ...meta })));
    NS.updateAllSyncedViews();
    await NS.loadTrackPipelineData();
    NS.showToast(`Activated track: ${NS.getTrackTitle(trackId)}`);
    if (goToRoadmap) NS.switchTab("roadmap", true);
  }

  async function loadRoadmap() {
    const state = NS.getState();
    NS.setLoading("roadmap-loading", true);
    try {
      const data = await NS.apiFetch("/api/roadmap", {
        method: "POST",
        body: { track_id: state.activeTrackId, current_skills: state.currentSkills, weekly_hours: state.weeklyHours, completed_task_ids: getActiveTrackCompletedTaskIds(state) },
      });
      state.roadmapData = data;
      renderRoadmap(data);
      NS.updateAllSyncedViews();
    } catch (err) {
      NS.showError(`Roadmap error: ${err.message}`);
    } finally {
      NS.setLoading("roadmap-loading", false);
    }
  }

  function buildRoadmapPhaseColumn(phaseNum, phaseTitle, phaseTasks) {
    const state = NS.getState();
    const doneCount = phaseTasks.filter((t) => t.completed || state.completedTaskIds.includes(t.task_id)).length;
    const col = NS.el("section", "glass-card phase-column", null, NS.el("div", "phase-header", null, NS.el("h3", "card-title", phaseTitle), NS.el("span", "badge badge--indigo", `${doneCount}/${phaseTasks.length}`)));
    if (phaseTasks.length === 0) {
      col.appendChild(NS.el("p", "card-sub", "No milestones in this phase."));
      return col;
    }
    phaseTasks.forEach((task) => {
      const checked = Boolean(task.completed) || state.completedTaskIds.includes(task.task_id);
      const cbId = `roadmap-task-${task.task_id}`;
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.id = cbId;
      cb.className = "task-checkbox";
      cb.checked = checked;
      cb.addEventListener("change", () => toggleRoadmapTask(task, cb.checked));

      const label = NS.el("label", "task-title-label", task.title);
      label.setAttribute("for", cbId);
      const body = NS.el("div", "task-body", null, label, NS.el("p", "task-deliverable", task.deliverable), NS.el("div", "task-tags", null, NS.el("span", "badge badge--cyan", task.linked_skill), NS.el("span", "badge badge--amber", `${task.estimated_hours}h`)));
      col.appendChild(NS.el("div", `task-item${checked ? " is-completed" : ""}`, null, cb, body));
    });
    return col;
  }

  function renderRoadmap(data) {
    if (!data) return;
    document.getElementById("roadmap-track-title").textContent = data.track_title || NS.getTrackTitle(data.track_id);
    document.getElementById("roadmap-weeks-pill").textContent = `${data.total_weeks} Weeks`;
    document.getElementById("roadmap-percent-pill").textContent = `${data.completion_percent}% Done`;
    document.getElementById("roadmap-progress-bar").style.width = `${data.completion_percent}%`;
    document.getElementById("roadmap-next-action").textContent = data.next_best_action || "Complete the next milestone to accelerate readiness.";

    const phaseNames = { 1: "Phase 1 · Foundations", 2: "Phase 2 · Core Mastery", 3: "Phase 3 · Applied Build", 4: "Phase 4 · Launch & Hiring" };
    const tasks = Array.isArray(data.tasks) ? data.tasks : [];
    document.getElementById("roadmap-phases-grid").replaceChildren(
      ...[1, 2, 3, 4].map((p) => buildRoadmapPhaseColumn(p, phaseNames[p], tasks.filter((t) => t.phase === p)))
    );
  }

  async function toggleRoadmapTask(task, isChecked) {
    const state = NS.getState();
    if (isChecked) {
      if (!state.completedTaskIds.includes(task.task_id)) state.completedTaskIds = [...state.completedTaskIds, task.task_id];
      if (task.linked_skill && NS.addSkillToState(task.linked_skill)) {
        populateDiscoverFormFromState();
        NS.showToast(`Completed milestone & added skill: ${task.linked_skill}`);
      } else {
        NS.showToast(`Milestone completed: ${task.title}`);
      }
    } else {
      state.completedTaskIds = state.completedTaskIds.filter((id) => id !== task.task_id);
    }
    NS.updateAllSyncedViews();
    await loadRoadmap();
    renderSkillGapMatrix();
  }

  function applyLearnModules(modules) {
    const state = NS.getState();
    state.learnModules = Array.isArray(modules) ? modules : [];
    if (state.learnModules.length > 0 && (!state.selectedQuizSkill || !state.learnModules.some((m) => m.skill === state.selectedQuizSkill))) {
      state.selectedQuizSkill = state.learnModules[0].skill;
    }
    renderSkillGapMatrix();
    renderLearnModules();
    renderQuizPanel();
  }

  async function loadLearnModules() {
    NS.setLoading("learn-loading", true);
    try {
      const data = await NS.apiFetch(`/api/learn/${encodeURIComponent(NS.getState().activeTrackId)}`);
      applyLearnModules(data && Array.isArray(data.modules) ? data.modules : []);
    } catch (err) {
      NS.showError(`Learn modules error: ${err.message}`);
    } finally {
      NS.setLoading("learn-loading", false);
    }
  }

  function selectQuizSkillAndFocus(skillName) {
    NS.getState().selectedQuizSkill = skillName;
    const resultBox = document.getElementById("quiz-result-box");
    if (resultBox) resultBox.hidden = true;
    renderLearnModules();
    renderQuizPanel();
    const quizHeading = document.getElementById("quiz-skill-heading");
    if (quizHeading) {
      quizHeading.setAttribute("tabindex", "-1");
      quizHeading.focus();
    }
    NS.announce(`Loaded 3-question verification quiz for ${skillName}.`);
  }

  function renderSkillGapMatrix() {
    const state = NS.getState();
    const cloud = document.getElementById("learn-skill-gaps");
    const meta = NS.getTrackCatalog()[state.activeTrackId] || DEFAULT_TRACK_META[state.activeTrackId] || DEFAULT_TRACK_META.ai_ml_engineer;
    const coreSkills = Array.isArray(meta.core_skills) ? meta.core_skills : [];
    if (coreSkills.length === 0) {
      cloud.replaceChildren(NS.el("span", "card-sub", "No track skills loaded yet."));
      return;
    }
    cloud.replaceChildren(
      ...coreSkills.map((skill) => {
        const isGithub = (state.githubProvenSkills || []).some((s) => skillMatches(s, skill));
        const isVerified = (state.verifiedSkills || []).some((s) => skillMatches(s, skill));
        const hasCurrent = (state.currentSkills || []).some((s) => skillMatches(s, skill));
        const matchingMod = (state.learnModules || []).find((m) => normalizeSkill(m.skill) === normalizeSkill(skill) || skillMatches(m.skill, skill));
        const cls = isGithub || isVerified ? "badge badge--emerald" : hasCurrent ? "badge badge--cyan" : "badge badge--amber";
        const suffix = isGithub ? "GitHub-Proven" : isVerified ? "Quiz-Verified" : hasCurrent ? "Self-Reported" : "Gap";
        const label = `${skill} · ${suffix}`;
        return matchingMod ? NS.btnEl(`${cls} badge--interactive`, `${label} · Quiz →`, () => selectQuizSkillAndFocus(matchingMod.skill)) : NS.el("span", cls, label);
      })
    );
  }

  function renderLearnModules() {
    const state = NS.getState();
    document.getElementById("learn-modules-list").replaceChildren(
      ...(state.learnModules || []).map((mod) => {
        const isSelected = mod.skill === state.selectedQuizSkill;
        const isVerified = hasSkill(state.verifiedSkills, mod.skill);
        const resList = NS.el("ul", "resource-links", null, (mod.resources || []).map((r) => NS.el("li", "", null, NS.extLink(r.url, r.title || r.url) || (r.title || "Resource"))));
        return NS.el(
          "article",
          `glass-card module-card${isSelected ? " is-selected" : ""}`,
          null,
          NS.el("div", "card-head-between", null, NS.el("h3", "card-title", mod.skill), NS.el("span", `badge ${isVerified ? "badge--emerald" : "badge--amber"}`, isVerified ? "Verified" : "Needs Quiz")),
          NS.el("p", "card-sub", mod.summary),
          resList,
          NS.el("div", "form-actions", null, NS.btnEl(`btn ${isSelected ? "btn--secondary" : "btn--primary"} btn--sm`, isSelected ? "Active in Quiz Panel" : "Take 3-Question Quiz", () => selectQuizSkillAndFocus(mod.skill)))
        );
      })
    );
  }

  function renderQuizPanel() {
    const state = NS.getState();
    const heading = document.getElementById("quiz-skill-heading");
    const form = document.getElementById("learn-quiz-form");
    const mod = (state.learnModules || []).find((m) => m.skill === state.selectedQuizSkill);
    if (!mod || !Array.isArray(mod.questions) || mod.questions.length === 0) {
      heading.textContent = "Select a module to start verification";
      form.hidden = true;
      return;
    }

    heading.textContent = `Verify Skill: ${mod.skill}`;
    form.hidden = false;
    document.getElementById("quiz-result-box").hidden = true;
    document.getElementById("quiz-questions-container").replaceChildren(
      ...mod.questions.map((q, qIdx) => {
        const optsWrap = NS.el("div", "quiz-options-list");
        (q.options || []).forEach((optText, optIdx) => {
          const inputId = `quiz-q-${qIdx}-opt-${optIdx}`;
          const row = NS.el("label", "quiz-option-row");
          row.setAttribute("for", inputId);
          const radio = document.createElement("input");
          radio.type = "radio";
          radio.name = `quiz_q_${qIdx}`;
          radio.id = inputId;
          radio.value = String(optIdx);
          if (optIdx === 0) radio.required = true;
          row.append(radio, NS.el("span", "", optText));
          optsWrap.appendChild(row);
        });
        return NS.el("fieldset", "quiz-question-fieldset", null, NS.el("legend", "", `Q${qIdx + 1}. ${q.prompt}`), optsWrap);
      })
    );
  }

  async function submitSkillQuiz(event) {
    event.preventDefault();
    const state = NS.getState();
    const mod = (state.learnModules || []).find((m) => m.skill === state.selectedQuizSkill);
    if (!mod) return;

    const answers = [];
    for (let i = 0; i < mod.questions.length; i += 1) {
      const selected = document.querySelector(`input[name="quiz_q_${i}"]:checked`);
      if (!selected) {
        NS.showError(`Please select an answer for Question ${i + 1}.`);
        return;
      }
      answers.push(Number(selected.value));
    }

    const submitBtn = document.getElementById("btn-submit-quiz");
    submitBtn.disabled = true;
    try {
      const result = await NS.apiFetch("/api/learn/quiz", { method: "POST", body: { track_id: state.activeTrackId, skill_name: mod.skill, answers } });
      renderQuizResultBox(result);
    } catch (err) {
      NS.showError(`Quiz grading failed: ${err.message}`);
    } finally {
      submitBtn.disabled = false;
    }
  }

  function renderQuizResultBox(result) {
    const state = NS.getState();
    const resultBox = document.getElementById("quiz-result-box");
    resultBox.hidden = false;
    resultBox.replaceChildren(
      NS.el("div", "card-head-between", null, NS.el("strong", "", `Score: ${result.score_percent}% (${result.correct_count}/${result.total_questions})`), NS.el("span", `badge ${result.badge_unlocked ? "badge--emerald" : "badge--amber"}`, result.badge_unlocked ? "Badge Unlocked!" : "Keep Practicing")),
      NS.el("p", "", result.feedback),
      NS.el("p", "card-sub", `Next topic: ${result.next_recommended_topic}`)
    );
    if (result.badge_unlocked) {
      if (!hasSkill(state.verifiedSkills, result.skill_name)) state.verifiedSkills = [...state.verifiedSkills, result.skill_name];
      if (result.evidence_token && !state.evidenceTokens.includes(result.evidence_token)) state.evidenceTokens = [...state.evidenceTokens, result.evidence_token];
      NS.addSkillToState(result.skill_name);
      populateDiscoverFormFromState();
      renderSkillGapMatrix();
      renderLearnModules();
      NS.updateAllSyncedViews();
      NS.showToast(`Verified Badge unlocked for ${result.skill_name}!`);
    }
  }

  async function loadProjects() {
    const state = NS.getState();
    NS.setLoading("projects-loading", true);
    try {
      const data = await NS.apiFetch(`/api/projects/${encodeURIComponent(state.activeTrackId)}`);
      state.projectsData = data && Array.isArray(data.projects) ? data.projects : [];
      renderProjects();
    } catch (err) {
      NS.showError(`Projects error: ${err.message}`);
    } finally {
      NS.setLoading("projects-loading", false);
    }
  }

  function renderProjects() {
    const state = NS.getState();
    document.getElementById("projects-grid").replaceChildren(
      ...(state.projectsData || []).map((proj) => {
        const isShipped = state.shippedProjects.some((p) => p.project_id === proj.project_id);
        const top = NS.el(
          "div",
          "stack-col",
          null,
          NS.el("div", "card-head-between", null, NS.el("h3", "card-title", proj.title), NS.el("span", `badge ${isShipped ? "badge--emerald" : "badge--indigo"}`, isShipped ? "Shipped · In Resume" : proj.difficulty)),
          NS.el("p", "card-sub", proj.impact_summary),
          NS.el("div", "pill-cloud", null, (proj.tech_stack || []).map((t) => NS.el("span", "badge badge--cyan", t))),
          NS.el("ul", "project-deliverables", null, (proj.deliverables || []).map((d) => NS.el("li", "", d))),
          NS.el("div", "bullet-preview-box", null, NS.el("strong", "", "Resume Bullet: "), proj.resume_bullet || "")
        );
        const actions = NS.el(
          "div",
          "form-actions",
          null,
          NS.btnEl(`btn ${isShipped ? "btn--ghost" : "btn--emerald"} btn--sm`, isShipped ? "Unmark Shipped" : "Mark Project Shipped", () => toggleShippedProject(proj)),
          isShipped && NS.btnEl("btn btn--secondary btn--sm", "View in Resume", () => NS.switchTab("identity", true))
        );
        return NS.el("article", `glass-card project-card${isShipped ? " is-shipped" : ""}`, null, top, actions);
      })
    );
  }

  function toggleShippedProject(proj) {
    const state = NS.getState();
    const exists = state.shippedProjects.some((p) => p.project_id === proj.project_id);
    if (!exists) {
      state.shippedProjects = [...state.shippedProjects, { project_id: proj.project_id, title: proj.title, tech_stack: proj.tech_stack || [], resume_bullet: proj.resume_bullet || "" }];
      if (proj.resume_bullet && !state.resumeBullets.includes(proj.resume_bullet)) state.resumeBullets = [proj.resume_bullet, ...state.resumeBullets];
      (proj.tech_stack || []).slice(0, 3).forEach((tech) => NS.addSkillToState(tech));
      populateDiscoverFormFromState();
      NS.showToast(`Shipped "${proj.title}" & synced bullet to Block 6 Resume!`);
    } else {
      state.shippedProjects = state.shippedProjects.filter((p) => p.project_id !== proj.project_id);
      if (proj.resume_bullet) state.resumeBullets = state.resumeBullets.filter((b) => b !== proj.resume_bullet);
      NS.showToast(`Removed "${proj.title}" from shipped projects.`);
    }
    renderProjects();
    NS.updateAllSyncedViews();
  }

  async function runGitHubAnalysis() {
    const input = document.getElementById("github-username-input");
    const username = input ? input.value.trim() : "";
    if (!username) return;
    NS.setLoading("github-loading", true);
    try {
      const res = await NS.apiFetch("/api/github/analyze", { method: "POST", body: { username, track_id: NS.getState().activeTrackId } });
      renderGitHubResults(res);
      NS.showToast(`Analyzed GitHub Proof-of-Work for @${res.username} (${res.proof_of_work_score}/100).`);
    } catch (err) {
      NS.showError(`GitHub verification failed: ${err.message}`);
    } finally {
      NS.setLoading("github-loading", false);
    }
  }

  function buildGitHubRepoCard(repo, evidenceToken) {
    const projectId = `gh_${repo.name}`;
    const isImported = () => NS.getState().shippedProjects.some((p) => p.project_id === projectId);
    const statusBadge = NS.el("span", "badge badge--emerald", "Imported to ATS Resume ✓");
    const importBtn = NS.btnEl("btn btn--primary btn--sm", "Import to ATS Resume");
    const syncState = () => {
      const imported = isImported();
      statusBadge.hidden = !imported;
      importBtn.textContent = imported ? "Remove from Resume" : "Import to ATS Resume";
      importBtn.className = `btn ${imported ? "btn--ghost" : "btn--primary"} btn--sm`;
    };
    syncState();
    importBtn.addEventListener("click", () => {
      const state = NS.getState();
      const techStack = repo.language && normalizeSkill(repo.language) !== "multi-stack" ? [repo.language] : [];
      if (!isImported() && evidenceToken && !state.evidenceTokens.includes(evidenceToken)) state.evidenceTokens = [...state.evidenceTokens, evidenceToken];
      toggleShippedProject({ project_id: projectId, title: `${repo.name} (GitHub)`, tech_stack: techStack, resume_bullet: repo.resume_bullet });
      syncState();
    });
    return NS.el("div", "mini-card", null, NS.el("div", "card-head-between", null, NS.el("strong", "", `${repo.name} (${repo.language})`), statusBadge), NS.el("p", "card-sub", repo.description), NS.extLink(repo.url, "View Repository on GitHub"), importBtn);
  }

  function renderGitHubResults(res) {
    const state = NS.getState();
    const box = document.getElementById("github-results-box");
    if (!box) return;
    box.hidden = false;
    const badgeWrap = NS.el(
      "div",
      "pill-cloud",
      null,
      NS.el("span", "badge badge--emerald", `Proof Score: ${res.proof_of_work_score}/100`),
      NS.el("span", "badge badge--cyan", `${res.public_repo_count} Repos · ${res.total_stars} Stars`),
      NS.el("span", "badge badge--indigo", `Mode: ${res.mode}`)
    );
    const syncBtn = NS.btnEl("btn btn--secondary btn--sm", "Sync Detected Skills", () => {
      (res.detected_skills || []).forEach((sk) => {
        if (normalizeSkill(sk) === "multi-stack") return;
        NS.addSkillToState(sk);
        if (!hasSkill(state.githubProvenSkills, sk)) state.githubProvenSkills = [...state.githubProvenSkills, sk];
      });
      if (res.evidence_token && !state.evidenceTokens.includes(res.evidence_token)) state.evidenceTokens = [...state.evidenceTokens, res.evidence_token];
      populateDiscoverFormFromState();
      NS.updateAllSyncedViews();
      renderSkillGapMatrix();
      NS.showToast("Synced GitHub-proven skills into your profile & resume.");
    });
    box.replaceChildren(
      NS.el("div", "card-head-between", null, badgeWrap, syncBtn),
      NS.el("p", "card-sub", res.recommendation),
      NS.el("div", "github-repo-grid", null, (res.repos || []).map((repo) => buildGitHubRepoCard(repo, res.evidence_token)))
    );
  }

  Object.assign(NS, {
    populateDiscoverFormFromState, renderQuickInputChips, buildCatalogTrackCard,
    renderCatalogPreviewCards, buildDiscoverRecCard, renderDiscoverResults,
    runDiscover, activateTrack, loadRoadmap, buildRoadmapPhaseColumn,
    renderRoadmap, toggleRoadmapTask, applyLearnModules, loadLearnModules,
    selectQuizSkillAndFocus, renderSkillGapMatrix, renderLearnModules,
    renderQuizPanel, submitSkillQuiz, renderQuizResultBox, loadProjects,
    renderProjects, toggleShippedProject, runGitHubAnalysis,
    buildGitHubRepoCard, renderGitHubResults,
  });
})();
