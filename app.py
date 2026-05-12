import streamlit as st
import pandas as pd
from recommender import recommend_recipes, generate_grocery_list

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Grocery Recommender",
    page_icon="🥗",
    layout="wide",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600&family=DM+Serif+Display&display=swap');

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'DM Serif Display', serif; }

    .stApp { background: #f8f5f0; }

    .recipe-card {
        background: white;
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 1rem;
        border-left: 5px solid #e07b39;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    }
    .recipe-title { font-size: 1.1rem; font-weight: 600; color: #1a1a1a; }
    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
        margin: 2px;
    }
    .badge-cuisine { background: #fde8d8; color: #c0502a; }
    .badge-tag { background: #eaf3e8; color: #3a7a34; }
    .score-pill {
        float: right;
        background: #1a1a1a;
        color: white;
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .stat-row { margin: 0.6rem 0 0.4rem 0; color: #555; font-size: 0.88rem; }
  
    .grocery-chip {
        display: inline-block;
        background: #fff8f2;
        border: 1px solid #f0cdb0;
        border-radius: 20px;
        padding: 4px 14px;
        margin: 4px;
        font-size: 0.82rem;
        color: #7a3a10;
    }
</style>
""", unsafe_allow_html=True)





# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Your Preferences")

    diet = st.radio("Diet", ["veg", "non-veg"], horizontal=True)

    max_calories = st.slider("Max Calories", 100, 600, 350, step=10)

    allergies_input = st.text_input(
        "Allergies (comma-separated)",
        placeholder="e.g. milk, egg, nuts",
    )

    preferences_input = st.multiselect(
        "I prefer meals that are…",
        ["quick", "high-protein", "light", "spicy", "breakfast",
         "comfort", "high-fiber", "lean", "indulgent"],
    )

    top_n = st.slider("Number of recommendations", 3, 10, 6)

   

    recommend_btn = st.button("🔍 Find Recipes", use_container_width=True, type="primary")


# ── Main area ──────────────────────────────────────────────────────────────────
st.markdown("# 🥗 Personalized Meal Recommendation System")
st.markdown("*Nutrition-based recipe recommendations tailored to user preferences and dietary needs.*")
st.divider()

if recommend_btn:
    allergies = [a.strip() for a in allergies_input.split(",") if a.strip()]

    with st.spinner("Finding the best recipes for you…"):
        recipes = recommend_recipes(
            diet=diet,
            max_calories=max_calories,
            allergies=allergies,
            preferences=preferences_input,
            top_n=top_n,
        )

    if recipes.empty:
        st.warning("No recipes matched your filters. Try relaxing your calorie limit or removing some allergens.")
        st.stop()

    # ── Metrics row ──────────────────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Recipes Found", len(recipes))
    col2.metric("Avg Calories", f"{recipes['Calories'].mean():.0f} kcal")
    col3.metric("Avg Protein", f"{recipes['Protein'].mean():.1f} g")
    col4.metric("Top Score", f"{recipes['Score'].max():.1f} / 100")

    st.markdown("---")
    st.markdown("### 🍽️ Recommended Recipes")

 
    for _, row in recipes.iterrows():
        tags_html = "".join(
            f'<span class="badge badge-tag">{t.strip()}</span>'
            for t in str(row.get("Tags", "")).split(";") if t.strip()
        )
        cuisine_html = f'<span class="badge badge-cuisine">{row.get("Cuisine","")}</span>'

        

        prep = row.get("PrepTime", "?")
        protein = row.get("Protein", "?")
        fiber = row.get("Fiber", "?")

        st.markdown(f"""
        <div class="recipe-card">
            <span class="score-pill">Score {row['Score']}</span>
            <div class="recipe-title">{row['Recipe']}</div>
            <div style="margin:6px 0">{cuisine_html} {tags_html}</div>
            <div class="stat-row">
                🔥 {row['Calories']} kcal &nbsp;|&nbsp;
                💪 {protein}g protein &nbsp;|&nbsp;
                🌿 {fiber}g fiber &nbsp;|&nbsp;
                ⏱ {prep} min
            </div>
           
        </div>
        """, unsafe_allow_html=True)

    # ── Grocery list ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 🛒 Grocery List")
    grocery_list = generate_grocery_list(recipes)

    chips_html = "".join(
        f'<span class="grocery-chip">🧺 {item}</span>' for item in grocery_list
    )
    st.markdown(f'<div style="line-height:2.4">{chips_html}</div>', unsafe_allow_html=True)

    st.markdown("---")
    # Download button
    grocery_df = pd.DataFrame({"Ingredient": grocery_list})
    st.download_button(
        "⬇️ Download Grocery List as CSV",
        data=grocery_df.to_csv(index=False),
        file_name="grocery_list.csv",
        mime="text/csv",
    )

else:
    st.info("👈 Set your preferences in the sidebar and click **Find Recipes**.")