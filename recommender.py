import pandas as pd
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "recipes.csv")


def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def _is_safe(ingredients: str, allergies: list[str]) -> bool:
    """Return True if no allergen appears in the ingredient list."""
    ing_list = [i.strip().lower() for i in ingredients.split(",")]
    return not any(allergen in ing_list for allergen in allergies)


def _score_recipe(row: pd.Series, max_calories: int, preferences: list[str]) -> float:
    """
    Composite score (0–100) balancing nutrition, calorie fit, and user preferences.

    Components
    ----------
    calorie_score   : 40 pts  – recipes closer to the calorie target score higher
    protein_score   : 25 pts  – higher protein is rewarded
    fiber_score     : 20 pts  – higher fiber is rewarded
    tag_bonus       :  15 pts  – bonus for matching user preference tags
    """
    # 1. Calorie proximity (40 pts) — penalise distance from target
    calorie_ratio = row["Calories"] / max_calories          # 0 < ratio <= 1
    calorie_score = 40 * (1 - abs(1 - calorie_ratio) * 0.5)

    # 2. Protein score (25 pts) — normalised against a 40 g ceiling
    protein_score = min(row.get("Protein", 0) / 40, 1.0) * 25

    # 3. Fiber score (20 pts) — normalised against a 12 g ceiling
    fiber_score = min(row.get("Fiber", 0) / 12, 1.0) * 20

    # 4. Tag bonus (15 pts) — +3 per matching preference tag
    recipe_tags = [t.strip().lower() for t in str(row.get("Tags", "")).split(";")]
    matched = sum(1 for p in preferences if p.lower() in recipe_tags)
    tag_bonus = min(matched * 3, 15)

    return round(calorie_score + protein_score + fiber_score + tag_bonus, 2)


def recommend_recipes(
    diet: str,
    max_calories: int,
    allergies: list[str],
    preferences: list[str] | None = None,
    top_n: int = 6,
) -> pd.DataFrame:
    """
    Filter and rank recipes.

    Parameters
    ----------
    diet          : 'veg' or 'non-veg'
    max_calories  : upper calorie limit
    allergies     : list of allergen strings to exclude
    preferences   : optional tag keywords (e.g. ['quick', 'high-protein'])
    top_n         : number of top-ranked recipes to return

    Returns
    -------
    DataFrame with a 'Score' column, sorted descending.
    """
    df = load_data()
    preferences = preferences or []

    # ── Hard filters ──────────────────────────────────────────────────────────
    filtered = df[
        (df["Diet"] == diet) &
        (df["Calories"] <= max_calories)
    ].copy()

    if allergies:
        clean_allergies = [a.strip().lower() for a in allergies if a.strip()]
        filtered = filtered[
            filtered["Ingredients"].apply(lambda x: _is_safe(x, clean_allergies))
        ]

    if filtered.empty:
        return filtered

    # ── Scoring ───────────────────────────────────────────────────────────────
    filtered["Score"] = filtered.apply(
        lambda row: _score_recipe(row, max_calories, preferences), axis=1
    )

    # Sort by score, return top N
    result = (
        filtered
        .sort_values("Score", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    # Reorder columns for display
    display_cols = ["Recipe", "Ingredients", "Cuisine", "Calories", "Protein", "Fiber",
                "PrepTime", "Diet", "Tags", "Score"]
    return result[[c for c in display_cols if c in result.columns]]


def generate_grocery_list(recipes: pd.DataFrame) -> list[str]:
    """Deduplicated, sorted grocery list from recommended recipes."""
    ingredients: set[str] = set()
    for item in recipes["Ingredients"]:
        for ing in item.split(","):
            ingredients.add(ing.strip().lower())
    return sorted(ingredients)

