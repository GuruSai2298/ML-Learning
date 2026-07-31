import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

def simple_agent():
    # Initialize the model (using your preferred 3.1 Flash Lite Preview)
    model = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview")

    print("Simple AI Agent is ready! Ask me any question. Type 'quit' to exit.")

    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ["quit", "exit"]:
            print("Goodbye!")
            break
        
        # Skip empty inputs to prevent API errors
        if not user_input:
            continue

        # Create messages
        system_message = SystemMessage(content="You are a helpful AI assistant.")
        human_message = HumanMessage(content=user_input)

        # Get response
        try:
            response = model.invoke([system_message, human_message])
            
            # Logic to extract clean text (handling the list/dict format)
            if isinstance(response.content, list) and len(response.content) > 0:
                clean_text = response.content[0].get('text', 'No text found')
            else:
                clean_text = response.content

            print(f"Agent: {clean_text}")
            print("-" * 50)
            
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Please set your GOOGLE_API_KEY in the .env file.")
    else:
        try:
            simple_agent()
        except KeyboardInterrupt:
            print("\nAgent shut down by user. Goodbye!")
        simple_agent()