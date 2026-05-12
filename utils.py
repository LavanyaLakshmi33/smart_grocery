"""Shared utility helpers for the Smart Grocery Recommender."""


def clean_ingredients(ingredients: str) -> list[str]:
    """Lowercase and strip whitespace from a comma-separated ingredient string."""
    return [i.strip().lower() for i in ingredients.split(",") if i.strip()]


def format_tags(tags: str) -> list[str]:
    """Split semicolon-separated tag string into a clean list."""
    return [t.strip().lower() for t in tags.split(";") if t.strip()]


def calorie_band(calories: int) -> str:
    """Return a human-readable calorie band label."""
    if calories < 200:
        return "light"
    if calories < 350:
        return "moderate"
    return "hearty"