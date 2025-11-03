import os
from flask import Flask, render_template, request, redirect, url_for, flash
import openai
import json

app = Flask(__name__)
app.secret_key = 'testkey'

# Set your OpenAI API key here or via environment variable
openai.api_key = os.getenv("OPENAI_API_KEY", "Hidden, edit back to restore function")

MODEL = "gpt-4o-mini"

PROMPT_TEMPLATE = """
You are an expert meal planner and nutritionist. 
Based on the following dietary preference, generate a structured 7-day dinner plan in strict JSON format.

Dietary goal: "{diet_goal}"

Requirements:
Return only ready-to-use JSON structured like this:
{{
  "week": [
    {{
      "day": "Monday",
      "meal_name": "...",
      "ingredients": ["...", "..."],
      "recipe_steps": ["...", "..."]
    }},
    ...(6 more, one per day, with unique meals)
  ]
}}

- Each day must have a creative, relevant meal name.
- Include 3–6 recipe steps per meal.
- Meals and ingredients must reflect the user's preference.

USER INPUT: {diet_goal}
RETURN JSON ONLY:
"""

def get_meal_plan(diet_goal):
    try:
        # test husk endring
        response = openai.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful meal planner."},
                {"role": "user", "content": PROMPT_TEMPLATE.format(diet_goal=diet_goal)}
            ],
            temperature=0.8,
            max_tokens=1200
        )
        ai_reply = response.choices[0].message.content
        data = json.loads(ai_reply)
        # Validate data
        if 'week' in data and len(data['week']) == 7:
            return data['week'], None
        else:
            return None, "AI did not provide a valid 7-day plan."
    except Exception as e:
        return None, f"Error: {e}"

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        diet_goal = request.form.get("diet_goal", "").strip()
        if not diet_goal:
            flash("Please describe your dietary goal.", "danger")
            return render_template("index.html")
        
        week, error = get_meal_plan(diet_goal)
        if error:
            flash(f"Sorry, could not generate meal plan. {error}", "danger")
            return render_template("index.html")
        return render_template("schedule.html", week=week, diet_goal=diet_goal)
    return render_template("index.html")

@app.errorhandler(500)
def handle_500(e):
    flash("An internal error occurred. Please try again.", "danger")
    return render_template("index.html"), 500

if __name__ == "__main__":
    app.run(debug=True)