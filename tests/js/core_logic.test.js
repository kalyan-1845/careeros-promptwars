"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");

const Constants = require("../../static/js/constants.js");
const Logic = require("../../static/js/core_logic.js");

test("roundHalfUp matches Python half-up rounding parity", () => {
  assert.equal(Logic.roundHalfUp(0, 8, 25), 0);
  assert.equal(Logic.roundHalfUp(4, 0, 25), 0);
  assert.equal(Logic.roundHalfUp(4, 8, 25), 13); // 12.5 -> 13
  assert.equal(Logic.roundHalfUp(1, 6, 15), 3); // 2.5 -> 3
  assert.equal(Logic.roundHalfUp(1, 6, 25), 4); // 4.166 -> 4
  assert.equal(Logic.roundHalfUp(10, 6, 15), 15); // clamped to weight
});

test("computeReadinessBreakdown computes 0/100, 100/100, cross-track scoping, and Multi-Stack omission", () => {
  const emptyState = {
    ...Constants.createDefaultState(),
    currentSkills: [],
    verifiedSkills: [],
    githubProvenSkills: [],
    completedTaskIds: [],
    shippedProjects: [],
  };
  const emptyBreakdown = Logic.computeReadinessBreakdown(emptyState);
  assert.equal(emptyBreakdown.total, 0);
  assert.equal(emptyBreakdown.tier, "Exploring Foundations");

  const allCore = Constants.DEFAULT_TRACK_META.ai_ml_engineer.core_skills;
  const fullState = {
    ...Constants.createDefaultState(),
    activeTrackId: "ai_ml_engineer",
    currentSkills: [...allCore],
    verifiedSkills: [...allCore],
    githubProvenSkills: ["Python", "PyTorch", "Docker"],
    completedTaskIds: [
      "aiml-p1-1",
      "aiml-p1-2",
      "aiml-p2-1",
      "aiml-p2-2",
      "aiml-p3-1",
      "aiml-p3-2",
      "aiml-p4-1",
      "aiml-p4-2",
    ],
    shippedProjects: [
      { project_id: "p1", title: "RAG Engine" },
      { project_id: "p2", title: "Eval Suite" },
    ],
  };
  const fullBreakdown = Logic.computeReadinessBreakdown(fullState);
  assert.equal(fullBreakdown.total, 100);
  assert.equal(fullBreakdown.tier, "Internship & Placement Ready");
  assert.deepEqual(
    fullBreakdown.segments.map((s) => s.value),
    [15, 25, 25, 35]
  );

  // Cross-track task IDs (aiml-*) must not count toward fullstack_cloud readiness
  const crossTrackState = {
    ...emptyState,
    activeTrackId: "fullstack_cloud",
    completedTaskIds: ["aiml-p1-1", "aiml-p1-2", "fsc-p1-1"],
  };
  const activeOnly = Logic.getActiveTrackCompletedTaskIds(crossTrackState);
  assert.deepEqual(activeOnly, ["fsc-p1-1"]);
  const crossBreakdown = Logic.computeReadinessBreakdown(crossTrackState);
  assert.equal(crossBreakdown.segments[2].value, Logic.roundHalfUp(1, 8, 25));

  // Multi-Stack must never contribute to skill overlap or GitHub proof points
  const multiStackState = {
    ...emptyState,
    currentSkills: ["Multi-Stack", "multi-stack"],
    verifiedSkills: ["Multi-Stack"],
    githubProvenSkills: ["Multi-Stack"],
  };
  const multiBreakdown = Logic.computeReadinessBreakdown(multiStackState);
  assert.equal(multiBreakdown.total, 0);
});

test("skillMatches enforces strict token boundaries", () => {
  assert.equal(Logic.skillMatches("SQL", "NoSQL"), false);
  assert.equal(Logic.skillMatches("NoSQL", "SQL"), false);
  assert.equal(Logic.skillMatches("C", "Docker"), false);
  assert.equal(Logic.skillMatches("AI", "FastAPI"), false);

  assert.equal(Logic.skillMatches("FastAPI", "Node.js / FastAPI"), true);
  assert.equal(Logic.skillMatches("C", "C / C++"), true);
  assert.equal(Logic.skillMatches("Python", "Python Scripting"), true);
  assert.equal(Logic.skillMatches("PostgreSQL", "PostgreSQL"), true);
});

test("personalizeOutreachBody replaces all placeholders with zero raw braces left", () => {
  const template =
    "Hi {recruiter_or_founder} / {connection}, I'm {name} ({student_name}) applying to {company} for {track} with {skills} and {project}. Extra: {{company}} {custom_note}.";
  const output = Logic.personalizeOutreachBody(template, {
    recipient: "Ananya",
    company: "Vertex Labs",
    studentName: "Aarav",
    activeTrackId: "ai_ml_engineer",
    skills: ["Python", "PyTorch", "FastAPI"],
    topProject: "Hybrid RAG Copilot",
  });

  assert.ok(output.includes("Ananya"));
  assert.ok(output.includes("Vertex Labs"));
  assert.ok(output.includes("Aarav"));
  assert.ok(output.includes("Hybrid RAG Copilot"));
  assert.equal(/\{[^}]*\}/.test(output), false);
  assert.equal(output.includes("{recruiter_or_founder}"), false);
  assert.equal(output.includes("{connection}"), false);
  assert.equal(output.includes("{company}"), false);
});

test("sanitizeMarkdownText, escapeHtml, and isSafeHttpUrl protect against unsafe inputs", () => {
  const md = Logic.sanitizeMarkdownText("> # Heading\n*bold* [link](url)");
  assert.equal(md.includes("\n"), false);
  assert.ok(md.startsWith("\\>"));
  assert.ok(md.includes("\\#"));
  assert.ok(md.includes("\\*bold\\*"));

  const escaped = Logic.escapeHtml(`<script>alert("x&'y")</script>`);
  assert.equal(
    escaped,
    "&lt;script&gt;alert(&quot;x&amp;&#39;y&quot;)&lt;/script&gt;"
  );

  assert.equal(Logic.isSafeHttpUrl("https://github.com/user/repo"), true);
  assert.equal(Logic.isSafeHttpUrl("http://localhost:8000/api/health"), true);
  assert.equal(Logic.isSafeHttpUrl("javascript:alert(1)"), false);
  assert.equal(Logic.isSafeHttpUrl("JAVASCRIPT:alert(1)"), false);
  assert.equal(Logic.isSafeHttpUrl("data:text/html,<script>alert(1)</script>"), false);
  assert.equal(Logic.isSafeHttpUrl(""), false);
});

test("buildResumeMarkdownText and buildResumeHtmlDocument escape untrusted fields", () => {
  const dirtyState = {
    ...Constants.createDefaultState(),
    studentName: '<img src=x onerror="alert(1)">',
    currentSkills: ["Python"],
    verifiedSkills: ["Python"],
    shippedProjects: [
      {
        project_id: "p1",
        title: "RAG <Bot>",
        tech_stack: ["Python"],
        resume_bullet: "Reduced latency by 40%",
      },
    ],
    resumeBullets: ["Built **fast** API"],
  };
  const html = Logic.buildResumeHtmlDocument(dirtyState, "AI & ML Systems Engineer");
  assert.equal(html.includes("<img"), false);
  assert.ok(html.includes("&lt;img src=x onerror=&quot;alert(1)&quot;&gt;"));

  const md = Logic.buildResumeMarkdownText(dirtyState, "AI & ML Systems Engineer");
  assert.ok(md.includes("Python (Quiz-Verified)"));
  assert.ok(md.includes("Built \\*\\*fast\\*\\* API"));
});

test("validateImportedWorkspaceState rejects malformed payloads and clamps/normalizes valid exports", () => {
  assert.throws(() => Logic.validateImportedWorkspaceState(null), /expected an object/i);
  assert.throws(() => Logic.validateImportedWorkspaceState("bad"), /expected an object/i);
  assert.throws(() => Logic.validateImportedWorkspaceState([]), /expected an object/i);
  assert.throws(
    () => Logic.validateImportedWorkspaceState({ unknown: true }),
    /missing CareerOS workspace fields/i
  );

  const normalized = Logic.validateImportedWorkspaceState(
    {
      schemaVersion: 1,
      activeTrackId: "nonexistent_track",
      studentName: "  Diya Nair  ",
      weeklyHours: 120,
      goalTimelineWeeks: 1,
      currentSkills: ["Python", "python", "Multi-Stack", "FastAPI", 42],
      verifiedSkills: ["PyTorch", "pytorch", "Multi-Stack"],
      githubProvenSkills: ["Docker", "docker", null],
      completedTaskIds: ["aiml-p1-1", "aiml-p1-1"],
      evidenceTokens: ["tok_abc", 123, null, "   ", "tok_abc", "tok_xyz"],
      opportunityStatuses: { opp1: "Saved", opp2: "INVALID_STATUS" },
    },
    Constants.createDefaultState,
    Constants.DEFAULT_TRACK_META
  );

  assert.equal(normalized.schemaVersion, 2);
  assert.equal(normalized.activeTrackId, "ai_ml_engineer");
  assert.equal(normalized.studentName, "Diya Nair");
  assert.equal(normalized.weeklyHours, 60);
  assert.equal(normalized.goalTimelineWeeks, 4);
  assert.deepEqual(normalized.currentSkills, ["Python", "FastAPI"]);
  assert.deepEqual(normalized.verifiedSkills, ["PyTorch"]);
  assert.deepEqual(normalized.githubProvenSkills, ["Docker"]);
  assert.deepEqual(normalized.completedTaskIds, ["aiml-p1-1"]);
  assert.deepEqual(normalized.evidenceTokens, ["tok_abc", "tok_xyz"]);
  assert.deepEqual(normalized.opportunityStatuses, { opp1: "Saved" });
});
