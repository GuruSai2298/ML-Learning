import os
import time
import datetime
import requests
import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

# Google API Imports
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

# --- CONFIG & AUTH ---
SCOPES = ['https://www.googleapis.com/auth/calendar']

@st.cache_resource
def get_calendar_service():
    """Handles Google Login. This runs once and saves a token.json."""
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # If this triggers, check your terminal for the login link!
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('calendar', 'v3', credentials=creds)

# --- TOOLS ---
@tool
def check_calendar(date: str) -> str:
    """Check Google Calendar for events on a specific date (Format: YYYY-MM-DD)."""
    try:
        service = get_calendar_service()
        target_date = datetime.datetime.strptime(date, "%Y-%m-%d")
        time_min = target_date.isoformat() + 'Z' 
        time_max = (target_date + datetime.timedelta(days=1)).isoformat() + 'Z'
        events_result = service.events().list(
            calendarId='primary', timeMin=time_min, timeMax=time_max,
            singleEvents=True, orderBy='startTime').execute()
        events = events_result.get('items', [])
        if not events: return f"No events on {date}."
        event_list = [f"Events on {date}:"]
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            time_str = start.split('T')[1][:5] if 'T' in start else "All Day"
            event_list.append(f"- {time_str}: {event['summary']}")
        return "\n".join(event_list)
    except Exception as e:
        return f"Calendar Error: {e}"

@tool
def create_calendar_event(title: str, start_time: str, end_time: str = None) -> str:
    """Create a new event. title: Name, start_time: 'YYYY-MM-DDTHH:MM:SS'."""
    try:
        service = get_calendar_service()
        if not end_time:
            start_dt = datetime.datetime.fromisoformat(start_time)
            end_time = (start_dt + datetime.timedelta(hours=1)).isoformat()
        event = {
            'summary': title,
            'start': {'dateTime': start_time, 'timeZone': 'America/Chicago'},
            'end': {'dateTime': end_time, 'timeZone': 'America/Chicago'},
        }
        service.events().insert(calendarId='primary', body=event).execute()
        return f"Successfully created event: {title}"
    except Exception as e:
        return f"Creation Error: {e}"

@tool
def delete_calendar_event(event_summary: str, date: str) -> str:
    """Deletes an event by name on a specific date."""
    try:
        service = get_calendar_service()
        target_date = datetime.datetime.strptime(date, "%Y-%m-%d")
        time_min = target_date.isoformat() + 'Z'
        time_max = (target_date + datetime.timedelta(days=1)).isoformat() + 'Z'
        events_result = service.events().list(calendarId='primary', timeMin=time_min, timeMax=time_max, singleEvents=True).execute()
        events = events_result.get('items', [])
        event_to_delete = next((e for e in events if event_summary.lower() in e['summary'].lower()), None)
        if not event_to_delete: return f"Event '{event_summary}' not found."
        service.events().delete(calendarId='primary', eventId=event_to_delete['id']).execute()
        return f"Deleted '{event_summary}'."
    except Exception as e:
        return f"Delete Error: {e}"

@tool
def get_dallas_weather() -> str:
    """Current weather for Dallas, TX."""
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=32.7767&longitude=-96.7970&current_weather=true&temperature_unit=fahrenheit"
        data = requests.get(url).json()
        temp = data['current_weather']['temperature']
        return f"Dallas weather: {temp}°F."
    except Exception as e:
        return f"Weather Error: {e}"

# --- INITIALIZE AGENT ---
# We initialize outside the UI loop for speed
tools = [check_calendar, create_calendar_event, delete_calendar_event, get_dallas_weather]
llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview", temperature=0)
agent = create_react_agent(llm, tools)

# Save the brain map (graph)
try:
    png_data = agent.get_graph().draw_mermaid_png()
    with open("graph.png", "wb") as f:
        f.write(png_data)
except:
    pass

# --- STREAMLIT UI ---
st.set_page_config(page_title="Dallas Concierge", page_icon="🤖")
st.title("🤖 Dallas Smart Concierge")

# Run Auth immediately on page load to prevent "Thinking" hangs
try:
    get_calendar_service()
except Exception:
    st.warning("🔑 Check your terminal to complete the Google Login!")

# Sidebar
with st.sidebar:
    st.header("Agent Brain")
    if os.path.exists("graph.png"):
        st.image("graph.png")
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- CHAT LOGIC ---
if prompt := st.chat_input("Ask me about your schedule..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Concierge is working..."):
            # A tiny pause helps prevent hitting the 15-requests-per-minute limit
            time.sleep(1) 
            
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            system_msg = f"You are a Smart Concierge. Today is {today}. Location: Dallas, TX. Confirm before deleting."
            
            try:
                result = agent.invoke({
                    "messages": [("system", system_msg), ("user", prompt)]
                })
                
                final_text = result["messages"][-1].content
                st.markdown(final_text)
                st.session_state.messages.append({"role": "assistant", "content": final_text})
                
            except Exception as e:
                if "429" in str(e):
                    st.error("🚦 **Rate Limit Hit!** Please wait 60 seconds. The Free Tier is currently full.")
                else:
                    st.error(f"Something went wrong: {e}")
