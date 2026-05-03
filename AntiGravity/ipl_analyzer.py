import os
import pandas as pd
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents import create_pandas_dataframe_agent

# Load environment variables
load_dotenv()

def run_analyzer():
    # Define file paths
    base_path = r"c:\Users\bablo\OneDrive\Desktop\ML Learning\AntiGravity\IPL 2008-2024"
    matches_path = os.path.join(base_path, "matches.csv")
    deliveries_path = os.path.join(base_path, "deliveries.csv")

    # Check if files exist
    if not os.path.exists(matches_path) or not os.path.exists(deliveries_path):
        print(f"Error: Could not find CSV files in {base_path}")
        return

    print("Loading IPL dataset...")
    try:
        df_matches = pd.read_csv(matches_path)
        # For deliveries, we might want to load a subset if it's too large for memory/context
        # But 27MB should be fine for pandas
        df_deliveries = pd.read_csv(deliveries_path)

        # Team name cleaning: Map Royal Challengers Bangalore to Bengaluru
        print("Cleaning team names...")
        for df in [df_matches, df_deliveries]:
            df.replace("Royal Challengers Bangalore", "Royal Challengers Bengaluru", inplace=True)
            # Also handle potentially quoted versions just in case
            df.replace("'Royal Challengers Bangalore'", "Royal Challengers Bengaluru", inplace=True)
            df.replace("\"Royal Challengers Bangalore\"", "Royal Challengers Bengaluru", inplace=True)
                    
    except Exception as e:
        print(f"Error loading CSV files: {e}")
        return

    print(f"Loaded {len(df_matches)} matches and {len(df_deliveries)} delivery records.")

    # Initialize Gemini model
    # Using the same model we fixed earlier
    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview", temperature=0)

    # Create the pandas agent
    # We pass both dataframes as a list
    agent = create_pandas_dataframe_agent(
        llm,
        [df_matches, df_deliveries],
        verbose=True,
        allow_dangerous_code=True, # Required for pandas agent to execute python
        handle_parsing_errors=True
    )

    print("\nIPL Analysis Agent is ready!")
    print("You can ask questions like:")
    print("- 'Which team won the most matches in 2024?'")
    print("- 'Who has the highest strike rate for CSK in 2023?'")
    print("- 'Show me the top 5 venues by average first innings score.'")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        user_query = input("Ask about IPL: ")
        if user_query.lower() in ['exit', 'quit']:
            break
        
        if not user_query.strip():
            continue

        print("\nAnalyzing...")
        try:
            # We provide context about the dataframes
            prompt = (
                f"You are an expert IPL data analyst. You have access to two dataframes:\n"
                f"1. df1: contains match-level data (id, season, city, date, winner, etc.)\n"
                f"2. df2: contains delivery-level data (match_id, inning, batting_team, bowler, batter, runs, etc.)\n"
                f"Answer the following question: {user_query}"
            )
            response = agent.invoke(prompt)
            print(f"\nResult: {response['output']}\n")
        except Exception as e:
            print(f"An error occurred during analysis: {e}\n")
        
        print("-" * 50)

if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("Please set your GOOGLE_API_KEY in the .env file.")
    else:
        run_analyzer()
