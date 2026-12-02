"""Domain catalog re-exports across tracks, learning modules, projects, and jobs."""

from app.services.catalog.jobs_outreach import INTERVIEW_QUESTIONS, OUTREACH_TEMPLATES
from app.services.catalog.learning_modules import LEARNING_MODULES
from app.services.catalog.projects_opps import CAPSTONE_PROJECTS, STUDENT_OPPORTUNITIES
from app.services.catalog.tracks_roadmaps import ROADMAP_TASKS, TRACK_CATALOG, TRACK_IDS

__all__ = [
    "TRACK_IDS",
    "TRACK_CATALOG",
    "ROADMAP_TASKS",
    "LEARNING_MODULES",
    "CAPSTONE_PROJECTS",
    "STUDENT_OPPORTUNITIES",
    "INTERVIEW_QUESTIONS",
    "OUTREACH_TEMPLATES",
]
