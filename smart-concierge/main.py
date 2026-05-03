import os
import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

# New Google API Imports
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from langchain_core.runnables.graph import MermaidDrawMethod

load_dotenv()

# This tells Google we only want permission to READ the calendar for now
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_calendar_service():
    """Handles the Google Login and returns a connected Calendar service."""
    creds = None
    # token.json stores your login session so you don't have to log in every time
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # THIS is the line that triggers the browser popup!
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
            
    return build('calendar', 'v3', credentials=creds)


@tool
def check_calendar(date: str) -> str:
    """Check the user's Google Calendar for appointments on a specific date (Format: YYYY-MM-DD)."""
    print(f"\n---> [SYSTEM: Fetching events for {date}...]\n")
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
        return f"Error: {e}"

@tool
def create_calendar_event(title: str, start_time: str, end_time: str = None) -> str:
    """
    Create a new event on the user's Google Calendar.
    - title: The name of the event
    - start_time: Format 'YYYY-MM-DDTHH:MM:SS' (e.g. 2026-03-21T15:00:00)
    - end_time: Optional. If missing, defaults to 1 hour after start.
    """
    print(f"\n---> [SYSTEM: Creating event: {title} at {start_time}...]\n")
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

        event = service.events().insert(calendarId='primary', body=event).execute()
        return f"Successfully created event: {title} (Link: {event.get('htmlLink')})"
    except Exception as e:
        return f"Failed to create event: {e}"

@tool
def delete_calendar_event(event_summary: str, date: str) -> str:
    """
    Finds and deletes an event by its name on a specific date (YYYY-MM-DD).
    """
    print(f"\n---> [SYSTEM: Searching to delete '{event_summary}' on {date}...]\n")
    try:
        service = get_calendar_service()
        
        # 1. Find the event first to get the ID
        target_date = datetime.datetime.strptime(date, "%Y-%m-%d")
        time_min = target_date.isoformat() + 'Z'
        time_max = (target_date + datetime.timedelta(days=1)).isoformat() + 'Z'
        
        events_result = service.events().list(
            calendarId='primary', timeMin=time_min, timeMax=time_max,
            singleEvents=True).execute()
        events = events_result.get('items', [])

        # 2. Look for a name match
        event_to_delete = None
        for e in events:
            if event_summary.lower() in e['summary'].lower():
                event_to_delete = e
                break
        
        if not event_to_delete:
            return f"Could not find an event named '{event_summary}' on {date}."

        # 3. Delete it
        service.events().delete(calendarId='primary', eventId=event_to_delete['id']).execute()
        return f"Successfully deleted '{event_summary}' from your calendar."
        
    except Exception as e:
        return f"Error deleting event: {e}"

import requests

@tool
def get_dallas_weather() -> str:
    """Fetches the current weather forecast for Dallas, TX."""
    print(f"\n---> [SYSTEM: Checking Dallas weather...]\n")
    try:
        # Dallas Coordinates: 32.7767° N, 96.7970° W
        url = "https://api.open-meteo.com/v1/forecast?latitude=32.7767&longitude=-96.7970&current_weather=true&temperature_unit=fahrenheit"
        response = requests.get(url)
        data = response.json()
        
        current = data['current_weather']
        temp = current['temperature']
        wind = current['windspeed']
        
        return f"The current weather in Dallas is {temp}°F with a wind speed of {wind} mph."
    except Exception as e:
        return f"Could not fetch weather: {e}"


# Update the tool list here!
tools = [check_calendar, create_calendar_event, delete_calendar_event, get_dallas_weather]

# Initialize Brain & Agent
llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview", temperature=0)
agent = create_react_agent(llm, tools)

# Chat Loop
print("🤖 Smart Concierge is online and connected to Google! (Type 'quit' to exit)")
print("-" * 50)

# --- THE VISUALIZER ---
try:
    # We'll use the simplest version to ensure it works across all versions
    png_data = agent.get_graph().draw_mermaid_png()
    with open("graph.png", "wb") as f:
        f.write(png_data)
    print("📍 Success! Your Agent Map has been saved as 'graph.png'")
except Exception as e:
    print(f"Drawing failed: {e}")
# ----------------------

while True:
    user_input = input("You: ")
    if user_input.lower() in ['quit', 'exit']:
        break

    # 1. Grab the exact date right now
    today_date = datetime.datetime.now().strftime("%Y-%m-%d")
    system_instructions = f"You are a helpful Smart Concierge. Today's real date is {today_date}. The user is in Dallas (America/Chicago timezone). You have the power to read, create, and delete calendar events. Always confirm with the user before deleting."

    # 2. Pass BOTH the hidden system date and your message into the graph!
    result = agent.invoke({
        "messages": [
            ("system", system_instructions),
            ("user", user_input)
        ]
    })
    
    final_message = result["messages"][-1].content
    
    if isinstance(final_message, list):
        print(f"\nConcierge: {final_message[0].get('text', '')}\n")
    else:
        print(f"\nConcierge: {final_message}\n")

