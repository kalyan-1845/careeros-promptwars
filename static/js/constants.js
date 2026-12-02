/* ==========================================================================
   CareerOS Shared Constants & Default State Factory
   ========================================================================== */
"use strict";

((root) => {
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

  /**
   * Create a fresh default CareerOS workspace state object.
   */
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
      shippedProjects: [],
      opportunitiesData: [],
      opportunityFilter: "All",
      opportunityStatuses: {},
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

  const exported = {
    STORAGE_KEY,
    FETCH_TIMEOUT_MS,
    TAB_ORDER,
    MAX_AGENT_MESSAGES,
    TRACK_TASK_PREFIXES,
    DEFAULT_TRACK_META,
    SUGGESTED_INTERESTS,
    SUGGESTED_SKILLS,
    PERSONAS,
    createDefaultState,
  };

  root.CareerOSConstants = exported;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exported;
  }
})(typeof globalThis !== "undefined" ? globalThis : window);
