import streamlit as pd_app # Custom alias for streamlit
import json
from google import genai
from google.genai import types

# This tells the cloud server to look inside a secure, hidden settings vault
MY_API_KEY = pd_app.secrets["GEMINI_API_KEY"]

# Initialize AI Client
client = genai.Client(api_key=MY_API_KEY)

# Set up the web page title and icon
pd_app.set_page_config(page_title="AI Smart Task Assistant", page_icon="🎯", layout="centered")

# App Header
pd_app.title("🎯 AI Smart Task Assistant")
pd_app.write("Type any massive goal, and let AI build you a clickable roadmap!")

# User input text box on the website
user_goal = pd_app.text_input("What is your massive goal?", placeholder="e.g., How to be a pro in COD Mobile")

if pd_app.button("Generate Roadmap", type="primary"):
    if user_goal.strip() == "":
        pd_app.warning("Please enter a goal first!")
    else:
        with pd_app.spinner("Analyzing and structuring your roadmap..."):
            try:
                # Call the AI model
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=f'Break down the task "{user_goal}" into a list of 5 actionable steps.',
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=types.Schema(
                            type=types.Type.OBJECT,
                            properties={
                                "goal_name": types.Schema(type=types.Type.STRING),
                                "steps": types.Schema(
                                    type=types.Type.ARRAY,
                                    items=types.Schema(type=types.Type.STRING)
                                ),
                            },
                            required=["goal_name", "steps"],
                        ),
                    ),
                )
                
                # Parse the JSON response
                data = json.loads(response.text)
                
                # Save the results in Streamlit's temporary memory
                pd_app.session_state['goal_title'] = data['goal_name']
                pd_app.session_state['steps_list'] = data['steps']
                
            except Exception as e:
                pd_app.error(f"Something went wrong: {e}")

# If we have generated steps, display them as interactive checkboxes!
if 'steps_list' in pd_app.session_state:
    pd_app.markdown("---")
    pd_app.subheader(f"📋 Roadmap: {pd_app.session_state['goal_title']}")
    
    # Render actual interactive checkboxes on the web page
    for i, step in enumerate(pd_app.session_state['steps_list'], 1):
        pd_app.checkbox(f"**Step {i}:** {step}", key=f"step_{i}")
        
    pd_app.balloons() # Celebratory effect when loaded!