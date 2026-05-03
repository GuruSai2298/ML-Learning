# === Standard Library ===
import os
import re
import json
import base64
import mimetypes
from pathlib import Path

# === Third-Party ===
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image  
from dotenv import load_dotenv
import openai  # Added for error handling
from openai import OpenAI
from anthropic import Anthropic
from html import escape

# Load environment variables from .env file
load_dotenv()

# === Env & Clients ===
openai_api_key = os.getenv("OPENAI_API_KEY")
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

# Both clients read keys from env by default; explicit is also fine:
openai_client = OpenAI(api_key=openai_api_key) if openai_api_key else OpenAI()
anthropic_client = Anthropic(api_key=anthropic_api_key) if anthropic_api_key else Anthropic()

def get_response(model: str, prompt: str) -> str:
    """
    Unified function to get text responses from OpenAI or Anthropic models.
    Includes error handling for quota and authentication issues.
    """
    try:
        if "claude" in model.lower() or "anthropic" in model.lower():
            # Anthropic Claude format
            message = anthropic_client.messages.create(
                model=model,
                max_tokens=1000,
                messages=[{"role": "user", "content": [{"type": "text", "text": prompt}]}],
            )
            return message.content[0].text

        else:
            # Standard OpenAI Chat Completion
            response = openai_client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content

    except openai.RateLimitError as e:
        # Specifically catches 'insufficient_quota' (Error 429)
        return (f"QUOTA ERROR: You have run out of credits or hit your monthly limit. "
                f"Please check your billing status at: https://platform.openai.com/usage \n"
                f"Details: {e}")
    
    except openai.AuthenticationError:
        return "AUTH ERROR: Your OpenAI API Key is invalid or missing. Check your .env file."
    
    except Exception as e:
        return f"GENERAL ERROR: {type(e).__name__} - {str(e)}"

# ... (rest of your image_openai_call and other helper functions)

def load_and_prepare_data(filepath):
    """Loads coffee sales data and prepares it for analysis."""
    df = pd.read_csv(filepath)
    # Perform any necessary preparation (e.g., date conversion)
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
    return df