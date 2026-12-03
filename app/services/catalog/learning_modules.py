"""Curated learning modules and mastery quizzes across all 5 tracks."""

from typing import Any

from app.services.catalog.learning_modules_ai_cloud import LEARNING_MODULES_AI_CLOUD
from app.services.catalog.learning_modules_data_sec import LEARNING_MODULES_DATA_SEC

LEARNING_MODULES: dict[str, Any] = {
    **LEARNING_MODULES_AI_CLOUD,
    **LEARNING_MODULES_DATA_SEC,
}

__all__ = [
    "LEARNING_MODULES",
    "LEARNING_MODULES_AI_CLOUD",
    "LEARNING_MODULES_DATA_SEC",
]
