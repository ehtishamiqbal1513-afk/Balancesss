import streamlit as st
from groq import Groq
import json
import os

# Page Configuration
st.set_page_config(
    page_title="Colleagues Balanced Diet Planner",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for clean UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E5631;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4A5568;
        margin-bottom: 1.5rem;
    }
    .macro-card {
        background-color: #F0FFF4;
        border-left: 5px solid #2F855A;
        padding: 1rem;
        border-radius: 6px;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🥗 Daily Balanced Diet Planner</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Personalized daily meal charts for <b>Ehtisham</b>, <b>Jazab</b>, and <b>Atizaz</b> powered by Groq AI</div>', unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.header("🔑 API & Model Settings")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.environ.get("GROQ_API_KEY", ""),
        help="Get your free API key from console.groq.com"
    )
    model_choice = st.selectbox(
        "Select Groq Model",
        options=[
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma2-9b-it"
        ],
        index=0
    )

    st.divider()
    st.subheader("📊 Balanced Diet Guidelines")
    st.info(
        "**Target Macronutrient Split:**\n"
        "- **Carbohydrates:** 45–65% (whole grains)\n"
        "- **Protein:** 10–35%\n"
        "- **Healthy Fats:** 20–35%\n"
        "- **Calories:** 2,000–2,500 kcal/day\n"
        "- **Hydration:** 8–10 glasses of water\n"
        "- **Essentials:** Plenty of vegetables, fruits & fiber"
    )

# Colleague Profiles
colleagues = {
    "Ehtisham": {
        "default_age": 28,
        "default_weight": 75,
        "default_height": 175,
        "default_activity": "Moderately Active (3-5 days/week)",
        "default_goal": "Maintain Weight & Sustained Office Energy",
        "default_prefs": "Balanced desi & continental meals, no pork, prefers high-fiber whole grains"
    },
    "Jazab": {
        "default_age": 27,
        "default_weight": 82,
        "default_height": 178,
        "default_activity": "Active (Gym / Sports 4-6 days/week)",
        "default_goal": "Lean Muscle Support & High Energy (2,400–2,500 kcal)",
        "default_prefs": "Higher protein within 10-35% range, chicken, fish, lentils, oats, nuts"
    },
    "Atizaz": {
        "default_age": 29,
        "default_weight": 70,
        "default_height": 172,
        "default_activity": "Lightly Active (Desk job + daily walks)",
        "default_goal": "Clean Balanced Nutrition & Healthy Digestion (2,000–2,150 kcal)",
        "default_prefs": "Lighter dinners, plenty of seasonal fruits, vegetables, yogurt, whole wheat"
    }
}

def generate_diet_plan(client, model, name, profile):
    prompt = f"""
Create a detailed, practical, and personalized 1-day balanced diet chart for **{name}** based on the following profile and nutritional framework:

### Individual Profile:
- **Name:** {name}
- **Age:** {profile['age']} years
- **Weight:** {profile['weight']} kg | **Height:** {profile['height']} cm
- **Activity Level:** {profile['activity']}
- **Primary Goal:** {profile['goal']}
- **Dietary Preferences / Notes:** {profile['prefs']}
- **Target Daily Calories:** {profile['calories']} kcal

### Mandatory Nutritional Guidelines:
1. **Macronutrient Distribution:**
   - **Carbohydrates:** {profile['carbs_pct']}% (emphasize whole grains like brown rice, whole wheat roti, oats, quinoa)
   - **Protein:** {profile['protein_pct']}% (lean meats, eggs, fish, lentils/daal, Greek yogurt, legumes)
   - **Healthy Fats:** {profile['fat_pct']}% (olive oil, nuts, seeds, avocado, fatty fish)
2. **Micronutrients & Fiber:** Include abundant vegetables, fresh fruits, and high-fiber foods throughout the day.
3. **Hydration:** Include an explicit schedule for **8–10 glasses of water** across the day.

### Required Output Format:
1. **Daily Nutritional Summary Table** (Total Calories, Carbs in grams & %, Protein in grams & %, Healthy Fats in grams & %, Fiber target in grams, Water intake).
2. **Structured Meal-by-Meal Plan** (Early Morning, Breakfast, Mid-Morning Snack, Lunch, Evening Snack, Dinner) with exact portion sizes, approximate calories, and macro breakdown per meal.
3. **Hydration & Fiber Checklist** tailored to {name}'s workday routine.
4. **Quick Prep Tips** for a busy colleague.
"""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert certified clinical nutritionist and dietitian. Provide accurate, practical, and well-structured daily meal plans tailored to individual caloric and macronutrient targets."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.6,
        max_tokens=2048
    )
    return response.choices[0].message.content

# Initialize session state for generated plans
if "diet_plans" not in st.session_state:
    st.session_state.diet_plans = {}

# Tabs for each colleague + All Colleagues Overview
tab1, tab2, tab3, tab4 = st.tabs(["👤 Ehtisham", "👤 Jazab", "👤 Atizaz", "📋 All Colleagues Summary"])

def render_colleague_tab(name, defaults):
    st.subheader(f"Customize Daily Diet for {name}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        age = st.number_input(f"Age ({name})", min_value=18, max_value=80, value=defaults["default_age"], key=f"age_{name}")
        weight = st.number_input(f"Weight in kg ({name})", min_value=40, max_value=180, value=defaults["default_weight"], key=f"wt_{name}")
        height = st.number_input(f"Height in cm ({name})", min_value=130, max_value=220, value=defaults["default_height"], key=f"ht_{name}")
    with col2:
        activity = st.selectbox(
            f"Activity Level ({name})",
            [
                "Sedentary (Mostly desk work)",
                "Lightly Active (Desk job + daily walks)",
                "Moderately Active (3-5 days/week)",
                "Active (Gym / Sports 4-6 days/week)"
            ],
            index=[
                "Sedentary (Mostly desk work)",
                "Lightly Active (Desk job + daily walks)",
                "Moderately Active (3-5 days/week)",
                "Active (Gym / Sports 4-6 days/week)"
            ].index(defaults["default_activity"]),
            key=f"act_{name}"
        )
        calories = st.slider(
            f"Target Daily Calories (kcal) ({name})",
            min_value=1800,
            max_value=2800,
            value=2200 if name == "Ehtisham" else (2450 if name == "Jazab" else 2050),
            step=50,
            key=f"cal_{name}"
        )
        goal = st.text_input(f"Health/Fitness Goal ({name})", value=defaults["default_goal"], key=f"goal_{name}")
    with col3:
        carbs_pct = st.slider(f"Carbohydrates % (45–65%) ({name})", 45, 65, 52, key=f"carb_{name}")
        protein_pct = st.slider(f"Protein % (10–35%) ({name})", 10, 35, 23 if name != "Jazab" else 26, key=f"prot_{name}")
        fat_pct = 100 - carbs_pct - protein_pct
        if 20 <= fat_pct <= 35:
            st.success(f"Healthy Fats: **{fat_pct}%** (Within 20–35% target)")
        else:
            st.warning(f"Healthy Fats: **{fat_pct}%** (Adjust Carbs/Protein so Fats stay in 20–35%)")

    prefs = st.text_area(f"Food Preferences / Allergies / Routine ({name})", value=defaults["default_prefs"], key=f"prefs_{name}")

    # Macro gram preview
    carb_g = round((calories * (carbs_pct / 100)) / 4)
    prot_g = round((calories * (protein_pct / 100)) / 4)
    fat_g = round((calories * (fat_pct / 100)) / 9)

    st.markdown(
        f'<div class="macro-card">'
        f'<b>{name}'s Daily Targets:</b> {calories} kcal | '
        f'<b>Carbs:</b> {carb_g}g ({carbs_pct}%) | '
        f'<b>Protein:</b> {prot_g}g ({protein_pct}%) | '
        f'<b>Healthy Fats:</b> {fat_g}g ({fat_pct}%) | '
        f'<b>Water:</b> 8–10 glasses'
        f'</div>',
        unsafe_allow_html=True
    )

    if st.button(f"✨ Generate {name}'s Daily Diet Plan", type="primary", key=f"btn_{name}"):
        if not api_key:
            st.error("Please enter your Groq API Key in the sidebar first.")
        elif not (20 <= fat_pct <= 35):
            st.error("Please adjust Carbs and Protein sliders so Healthy Fats fall between 20% and 35%.")
        else:
            with st.spinner(f"Creating personalized balanced diet chart for {name}..."):
                try:
                    client = Groq(api_key=api_key)
                    profile = {
                        "age": age,
                        "weight": weight,
                        "height": height,
                        "activity": activity,
                        "calories": calories,
                        "goal": goal,
                        "carbs_pct": carbs_pct,
                        "protein_pct": protein_pct,
                        "fat_pct": fat_pct,
                        "prefs": prefs
                    }
                    plan = generate_diet_plan(client, model_choice, name, profile)
                    st.session_state.diet_plans[name] = plan
                except Exception as e:
                    st.error(f"Error calling Groq API: {e}")

    if name in st.session_state.diet_plans:
        st.divider()
        st.markdown(st.session_state.diet_plans[name])
        st.download_button(
            label=f"📥 Download {name}'s Diet Chart (.md)",
            data=st.session_state.diet_plans[name],
            file_name=f"{name.lower()}_daily_diet_plan.md",
            mime="text/markdown",
            key=f"dl_{name}"
        )

with tab1:
    render_colleague_tab("Ehtisham", colleagues["Ehtisham"])

with tab2:
    render_colleague_tab("Jazab", colleagues["Jazab"])

with tab3:
    render_colleague_tab("Atizaz", colleagues["Atizaz"])

with tab4:
    st.subheader("📋 Team Diet Plans Overview")
    st.write("Generate all three colleagues' daily balanced diet plans in one click or review already generated plans below.")
    
    if st.button("🚀 Generate Plans for All Three Colleagues", type="primary"):
        if not api_key:
            st.error("Please enter your Groq API Key in the sidebar first.")
        else:
            client = Groq(api_key=api_key)
            for cname, cdefaults in colleagues.items():
                with st.spinner(f"Generating plan for {cname}..."):
                    try:
                        cal = st.session_state.get(f"cal_{cname}", 2200 if cname == "Ehtisham" else (2450 if cname == "Jazab" else 2050))
                        cp = st.session_state.get(f"carb_{cname}", 52)
                        pp = st.session_state.get(f"prot_{cname}", 23 if cname != "Jazab" else 26)
                        fp = 100 - cp - pp
                        profile = {
                            "age": st.session_state.get(f"age_{cname}", cdefaults["default_age"]),
                            "weight": st.session_state.get(f"wt_{cname}", cdefaults["default_weight"]),
                            "height": st.session_state.get(f"ht_{cname}", cdefaults["default_height"]),
                            "activity": st.session_state.get(f"act_{cname}", cdefaults["default_activity"]),
                            "calories": cal,
                            "goal": st.session_state.get(f"goal_{cname}", cdefaults["default_goal"]),
                            "carbs_pct": cp,
                            "protein_pct": pp,
                            "fat_pct": fp,
                            "prefs": st.session_state.get(f"prefs_{cname}", cdefaults["default_prefs"]),
                        }
                        st.session_state.diet_plans[cname] = generate_diet_plan(client, model_choice, cname, profile)
                    except Exception as e:
                        st.error(f"Error generating plan for {cname}: {e}")

    if st.session_state.diet_plans:
        combined_report = "# Daily Balanced Diet Plans — Ehtisham, Jazab & Atizaz\n\n"
        for cname in ["Ehtisham", "Jazab", "Atizaz"]:
            if cname in st.session_state.diet_plans:
                with st.expander(f"🥗 {cname}'s Daily Diet Chart", expanded=True):
                    st.markdown(st.session_state.diet_plans[cname])
                combined_report += f"---\n## {cname}\n\n{st.session_state.diet_plans[cname]}\n\n"
        
        st.download_button(
            label="📥 Download Combined Team Diet Report (.md)",
            data=combined_report,
            file_name="colleagues_balanced_diet_plans.md",
            mime="text/markdown"
        )
    else:
        st.info("No diet plans generated yet. Use individual tabs or click the button above to generate all three.")
