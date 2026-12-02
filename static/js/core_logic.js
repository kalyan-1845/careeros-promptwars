/* ==========================================================================
   CareerOS Pure Domain Logic — Matching, Readiness, Sanitization & Validation
   ========================================================================== */
"use strict";

((root) => {
  const Constants =
    typeof module !== "undefined" && module.exports
      ? require("./constants.js")
      : root.CareerOSConstants;

  const SHORT_SKILL_SYMBOLS = new Set(["c", "r"]);
  const ALLOWED_OPP_STATUSES = new Set(["Saved", "Applied", "Interviewing"]);

  function normalizeSkill(text) {
    return String(text || "").trim().toLowerCase().replace(/\s+/g, " ");
  }

  function uniqueCaseInsensitive(items) {
    const seen = new Set();
    const out = [];
    for (const raw of Array.isArray(items) ? items : []) {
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

  function filterSkillList(items) {
    return uniqueCaseInsensitive(
      (Array.isArray(items) ? items : []).filter(
        (item) => typeof item === "string" && normalizeSkill(item) !== "multi-stack"
      )
    );
  }

  function hasSkill(list, target) {
    const t = normalizeSkill(target);
    return Boolean(t) && (list || []).some((item) => normalizeSkill(item) === t);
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
    if (!u || !t || u === "multi-stack" || t === "multi-stack") return false;
    if (u === t) return true;
    const parts = t.split(/[/&]/).map((p) => normalizeSkill(p)).filter(Boolean);
    return parts.some((part) => {
      if (u === part) return true;
      if (isMatchablePart(part) && tokenMatchesBoundary(u, part)) return true;
      return isMatchablePart(u) && isMatchablePart(part) && tokenMatchesBoundary(part, u);
    });
  }

  function countCoreOverlap(userItems, targetItems) {
    const normUser = (userItems || [])
      .map((s) => normalizeSkill(s))
      .filter((s) => s && s !== "multi-stack");
    let hits = 0;
    (targetItems || []).forEach((target) => {
      if (normUser.some((u) => skillMatches(u, target))) {
        hits += 1;
      }
    });
    return hits;
  }

  function roundHalfUp(numerator, denominator, weight) {
    if (denominator <= 0 || numerator <= 0) return 0;
    return Math.min(weight, Math.floor((numerator / denominator) * weight + 0.5));
  }

  function getActiveTrackCompletedTaskIds(state, trackPrefixes) {
    const s = state || {};
    const completed = Array.isArray(s.completedTaskIds) ? s.completedTaskIds : [];
    const roadmap = s.roadmapData;
    if (
      roadmap &&
      roadmap.track_id === s.activeTrackId &&
      Array.isArray(roadmap.tasks) &&
      roadmap.tasks.length > 0
    ) {
      const validIds = new Set(roadmap.tasks.map((t) => t.task_id));
      return completed.filter((id) => validIds.has(id));
    }
    const prefixMap = trackPrefixes || Constants.TRACK_TASK_PREFIXES;
    const prefixes = prefixMap[s.activeTrackId] || [];
    if (prefixes.length === 0) return completed;
    return completed.filter((id) => prefixes.some((prefix) => String(id).startsWith(prefix)));
  }

  function computeReadinessBreakdown(state, trackCatalog) {
    const s = state || {};
    const catalog = trackCatalog || Constants.DEFAULT_TRACK_META;
    const meta =
      catalog[s.activeTrackId] ||
      Constants.DEFAULT_TRACK_META[s.activeTrackId] ||
      Constants.DEFAULT_TRACK_META.ai_ml_engineer;
    const coreSkills = Array.isArray(meta.core_skills) ? meta.core_skills : [];
    const denom = Math.max(1, coreSkills.length);
    const activeTasks = getActiveTrackCompletedTaskIds(s);

    const selfScore = roundHalfUp(countCoreOverlap(s.currentSkills, coreSkills), denom, 15);
    const quizScore = roundHalfUp(countCoreOverlap(s.verifiedSkills, coreSkills), denom, 25);
    const taskScore = roundHalfUp(Math.min(8, activeTasks.length), 8, 25);
    const gitHits = countCoreOverlap(s.githubProvenSkills, coreSkills);
    const uniqueProjects = new Set(
      (s.shippedProjects || [])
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

  function personalizeOutreachBody(templateBody, context = {}) {
    const srcState = context.state || context;
    const recipient = String(context.recipient || "").trim() || "Hiring Team";
    const company = String(context.company || "").trim() || "your team";
    const studentName =
      String(context.studentName || srcState.studentName || "").trim() || "Student Builder";
    const trackId = context.activeTrackId || srcState.activeTrackId || "ai_ml_engineer";
    const meta =
      (context.trackCatalog && context.trackCatalog[trackId]) ||
      Constants.DEFAULT_TRACK_META[trackId];
    const trackTitle = String(context.trackTitle || (meta && meta.title) || trackId);
    const skillsArr = Array.isArray(context.skills)
      ? context.skills
      : Array.isArray(srcState.currentSkills)
        ? srcState.currentSkills
        : [];
    const topSkills = skillsArr.slice(0, 3).join(", ") || "Python & Problem Solving";
    const shipped = Array.isArray(srcState.shippedProjects) ? srcState.shippedProjects : [];
    const topProject =
      String(context.topProject || (shipped[0] && shipped[0].title) || "").trim() ||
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
      /\{\{?\s*([a-z0-9_\s-]+?)\s*\}?\}/gi,
      (_, key) => {
        const normalizedKey = key.toLowerCase().replace(/[\s-]+/g, "_");
        return Object.prototype.hasOwnProperty.call(replacements, normalizedKey)
          ? replacements[normalizedKey]
          : normalizedKey.replace(/_/g, " ");
      }
    );
  }

  function sanitizeMarkdownText(text) {
    return String(text || "")
      .replace(/[\r\n]+/g, " ")
      .replace(/([\\`*_[\]<>|#])/g, "\\$1")
      .replace(/^(\s*)[>+\-]/g, "$1\\$&")
      .trim();
  }

  function escapeHtml(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function isSafeHttpUrl(rawUrl, baseOrigin) {
    const raw = String(rawUrl || "").trim();
    if (!raw) return false;
    try {
      const origin =
        baseOrigin ||
        (typeof window !== "undefined" && window.location && window.location.origin) ||
        "https://careeros.local";
      const parsed = new URL(raw, origin);
      return parsed.protocol === "https:" || parsed.protocol === "http:";
    } catch {
      return false;
    }
  }

  function formatResumeSkillBadge(skill, stateOrVerified, maybeGithub) {
    const isStateObj =
      stateOrVerified && !Array.isArray(stateOrVerified) && typeof stateOrVerified === "object";
    const verified = isStateObj ? stateOrVerified.verifiedSkills : stateOrVerified;
    const githubProven = isStateObj ? stateOrVerified.githubProvenSkills : maybeGithub;

    if (hasSkill(githubProven, skill)) {
      return { cls: "badge--emerald", label: `${skill} (GitHub-Proven)` };
    }
    if (hasSkill(verified, skill)) {
      return { cls: "badge--emerald", label: `${skill} (Quiz-Verified)` };
    }
    return { cls: "badge--cyan", label: `${skill} (Self-Reported)` };
  }

  function buildResumeMarkdownText(state, trackTitle) {
    const s = state || {};
    const safeName = sanitizeMarkdownText(s.studentName || "Student Builder");
    const safeYear = sanitizeMarkdownText(s.yearOfStudy || "");
    const safeTrack = sanitizeMarkdownText(trackTitle || s.activeTrackId || "");
    const skills = Array.isArray(s.currentSkills) ? s.currentSkills : [];
    const shipped = Array.isArray(s.shippedProjects) ? s.shippedProjects : [];
    const bullets = Array.isArray(s.resumeBullets) ? s.resumeBullets : [];

    const lines = [`# ${safeName}`, `**${safeYear}** | Target Track: **${safeTrack}**`, ""];
    if (s.atsResult && s.atsResult.linkedin_headline) {
      lines.push(`> ${sanitizeMarkdownText(s.atsResult.linkedin_headline)}`, "");
    }
    lines.push("## Skills");
    lines.push(
      skills.length > 0
        ? skills
            .map((sk) => sanitizeMarkdownText(formatResumeSkillBadge(sk, s).label))
            .join(" • ")
        : "No skills added yet."
    );
    lines.push("", "## Shipped Projects");
    if (shipped.length === 0) {
      lines.push("- No shipped projects added yet.");
    } else {
      shipped.forEach((p) => {
        const title = sanitizeMarkdownText(p.title);
        const detail = sanitizeMarkdownText(p.resume_bullet || (p.tech_stack || []).join(", "));
        lines.push(`- **${title}**: ${detail}`);
      });
    }
    lines.push("", "## Impact & Experience Bullets");
    if (bullets.length === 0) {
      lines.push("- No experience or proof bullets added yet.");
    } else {
      bullets.forEach((b) => lines.push(`- ${sanitizeMarkdownText(b)}`));
    }
    return lines.join("\n");
  }

  function buildResumeHtmlDocument(state, trackTitle) {
    const s = state || {};
    const safeName = escapeHtml(s.studentName || "Student Builder");
    const safeMeta = escapeHtml(`${s.yearOfStudy || ""} | ${trackTitle || s.activeTrackId || ""}`);
    const safeHeadline =
      s.atsResult && s.atsResult.linkedin_headline
        ? `<p class="headline">${escapeHtml(s.atsResult.linkedin_headline)}</p>`
        : "";
    const skills = Array.isArray(s.currentSkills) ? s.currentSkills : [];
    const shipped = Array.isArray(s.shippedProjects) ? s.shippedProjects : [];
    const bullets = Array.isArray(s.resumeBullets) ? s.resumeBullets : [];

    const skillsHtml = skills
      .map((sk) => `<span class="skill">${escapeHtml(formatResumeSkillBadge(sk, s).label)}</span>`)
      .join(" ");
    const projectsHtml = shipped
      .map(
        (p) =>
          `<li><strong>${escapeHtml(p.title)}:</strong> ${escapeHtml(
            p.resume_bullet || (p.tech_stack || []).join(", ")
          )}</li>`
      )
      .join("");
    const bulletsHtml = bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join("");

    return `<!DOCTYPE html>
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
  }

  function sanitizeShippedProjects(rawProjects) {
    if (!Array.isArray(rawProjects)) return [];
    const seen = new Set();
    const out = [];
    for (const proj of rawProjects) {
      if (!proj || typeof proj !== "object") continue;
      const projectId = String(proj.project_id || "").trim();
      const title = String(proj.title || "").trim();
      if (!projectId || !title) continue;
      const key = projectId.toLowerCase();
      if (seen.has(key)) continue;
      seen.add(key);
      out.push({
        project_id: projectId.slice(0, 80),
        title: title.slice(0, 140),
        tech_stack: filterSkillList(proj.tech_stack),
        resume_bullet: typeof proj.resume_bullet === "string" ? proj.resume_bullet.slice(0, 320) : "",
      });
    }
    return out;
  }

  function sanitizeOpportunityStatuses(rawStatuses) {
    if (!rawStatuses || typeof rawStatuses !== "object" || Array.isArray(rawStatuses)) {
      return {};
    }
    const clean = {};
    for (const [oppId, status] of Object.entries(rawStatuses)) {
      if (typeof oppId === "string" && oppId.trim() && ALLOWED_OPP_STATUSES.has(status)) {
        clean[oppId.trim()] = status;
      }
    }
    return clean;
  }

  function clampIntField(rawValue, minVal, maxVal, fallback) {
    const num = Number(rawValue);
    return Number.isFinite(num) ? Math.min(maxVal, Math.max(minVal, Math.round(num))) : fallback;
  }

  function sanitizeStringArray(rawArray, maxLength, fallback) {
    if (!Array.isArray(rawArray)) return fallback;
    return uniqueCaseInsensitive(
      rawArray.filter((x) => typeof x === "string" && x.trim().length > 0 && x.trim().length <= maxLength)
    );
  }

  function sanitizeImportedProfileFields(rawObject, base, catalog) {
    const safeTrack =
      typeof rawObject.activeTrackId === "string" &&
      Object.prototype.hasOwnProperty.call(catalog, rawObject.activeTrackId)
        ? rawObject.activeTrackId
        : base.activeTrackId;
    return {
      schemaVersion: 2,
      activeTab:
        typeof rawObject.activeTab === "string" && Constants.TAB_ORDER.includes(rawObject.activeTab)
          ? rawObject.activeTab
          : base.activeTab,
      activePersona:
        typeof rawObject.activePersona === "string" &&
        Object.prototype.hasOwnProperty.call(Constants.PERSONAS, rawObject.activePersona)
          ? rawObject.activePersona
          : null,
      studentName:
        typeof rawObject.studentName === "string" && rawObject.studentName.trim()
          ? rawObject.studentName.trim().slice(0, 80)
          : base.studentName,
      yearOfStudy:
        typeof rawObject.yearOfStudy === "string" && rawObject.yearOfStudy.trim()
          ? rawObject.yearOfStudy.trim().slice(0, 60)
          : base.yearOfStudy,
      weeklyHours: clampIntField(rawObject.weeklyHours, 2, 60, base.weeklyHours),
      goalTimelineWeeks: clampIntField(rawObject.goalTimelineWeeks, 4, 52, base.goalTimelineWeeks),
      interests: sanitizeStringArray(rawObject.interests, 60, base.interests),
      currentSkills: Array.isArray(rawObject.currentSkills)
        ? filterSkillList(rawObject.currentSkills)
        : base.currentSkills,
      confusionNote:
        typeof rawObject.confusionNote === "string"
          ? rawObject.confusionNote.slice(0, 500)
          : base.confusionNote,
      activeTrackId: safeTrack,
    };
  }

  function sanitizeImportedProgressFields(rawObject, base) {
    return {
      discovered: Boolean(rawObject.discovered),
      discoverResponse:
        rawObject.discoverResponse && typeof rawObject.discoverResponse === "object"
          ? rawObject.discoverResponse
          : null,
      completedTaskIds: sanitizeStringArray(rawObject.completedTaskIds, 60, []),
      selectedQuizSkill:
        typeof rawObject.selectedQuizSkill === "string" ? rawObject.selectedQuizSkill : null,
      verifiedSkills: Array.isArray(rawObject.verifiedSkills)
        ? filterSkillList(rawObject.verifiedSkills)
        : [],
      githubProvenSkills: Array.isArray(rawObject.githubProvenSkills)
        ? filterSkillList(rawObject.githubProvenSkills)
        : [],
      evidenceTokens: sanitizeStringArray(rawObject.evidenceTokens, 512, []),
      shippedProjects: sanitizeShippedProjects(rawObject.shippedProjects),
      opportunityFilter:
        typeof rawObject.opportunityFilter === "string" ? rawObject.opportunityFilter : "All",
      opportunityStatuses: sanitizeOpportunityStatuses(rawObject.opportunityStatuses),
      resumeBullets: sanitizeStringArray(rawObject.resumeBullets, 320, base.resumeBullets),
      atsResult:
        rawObject.atsResult && typeof rawObject.atsResult === "object" ? rawObject.atsResult : null,
      selectedQuestionId:
        typeof rawObject.selectedQuestionId === "string" ? rawObject.selectedQuestionId : null,
      practicedQuestions: sanitizeStringArray(rawObject.practicedQuestions, 60, []),
      agentActionHistory: sanitizeStringArray(rawObject.agentActionHistory, 160, []).slice(0, 12),
      agentMessages:
        Array.isArray(rawObject.agentMessages) && rawObject.agentMessages.length > 0
          ? rawObject.agentMessages
              .filter((m) => m && typeof m === "object" && typeof m.text === "string")
              .slice(-Constants.MAX_AGENT_MESSAGES)
          : base.agentMessages,
    };
  }

  function validateImportedWorkspaceState(rawObject, defaultStateFn, trackMeta) {
    if (!rawObject || typeof rawObject !== "object" || Array.isArray(rawObject)) {
      throw new Error("Invalid workspace JSON: expected an object.");
    }
    const recognizedKeys = [
      "schemaVersion",
      "activeTrackId",
      "studentName",
      "currentSkills",
      "weeklyHours",
      "goalTimelineWeeks",
      "completedTaskIds",
      "resumeBullets",
      "shippedProjects",
    ];
    if (!recognizedKeys.some((k) => Object.prototype.hasOwnProperty.call(rawObject, k))) {
      throw new Error("Invalid workspace JSON: missing CareerOS workspace fields.");
    }
    const base =
      typeof defaultStateFn === "function" ? defaultStateFn() : Constants.createDefaultState();
    const catalog =
      trackMeta && typeof trackMeta === "object" ? trackMeta : Constants.DEFAULT_TRACK_META;
    return {
      ...base,
      ...sanitizeImportedProfileFields(rawObject, base, catalog),
      ...sanitizeImportedProgressFields(rawObject, base),
    };
  }

  const exported = {
    uniqueCaseInsensitive,
    hasSkill,
    normalizeSkill,
    isMatchablePart,
    tokenMatchesBoundary,
    skillMatches,
    countCoreOverlap,
    roundHalfUp,
    getActiveTrackCompletedTaskIds,
    computeReadinessBreakdown,
    personalizeOutreachBody,
    sanitizeMarkdownText,
    escapeHtml,
    isSafeHttpUrl,
    formatResumeSkillBadge,
    buildResumeMarkdownText,
    buildResumeHtmlDocument,
    validateImportedWorkspaceState,
  };

  root.CareerOSLogic = exported;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exported;
  }
})(typeof globalThis !== "undefined" ? globalThis : window);
