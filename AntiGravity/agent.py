import os
from datetime import datetime
from dotenv import load_dotenv
from typing import Annotated, TypedDict, Union

load_dotenv() # Loads environment variables from a .env file

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode


# 1. Define the State
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# 2. Define the Nodes
def call_model(state: AgentState, tools):
    # Initialize the model and bind tools
    # Using gemini-3.1-flash-lite for better quota as per user request
    model = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview")
    model_with_tools = model.bind_tools(tools)
    
    # Get the messages from the state
    messages = state["messages"]
    
    # Inject current date as a system message if not already present
    # This ensures the LLM knows it's 2026
    current_date = datetime.now().strftime("%B %d, %Y")
    system_prompt = SystemMessage(
        content=f"You are a helpful AI assistant. The current date is {current_date}. "
                f"You have access to a search tool to provide accurate and up-to-date information for 2026."
    )
    
    # Prepend system prompt to messages for the current invocation
    # (In a real app, you might want to manage this more carefully in the state)
    response = model_with_tools.invoke([system_prompt] + messages)
    
    return {"messages": [response]}


def should_continue(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    # If the LLM makes a tool call, then we route to the "tools" node
    if last_message.tool_calls:
        return "tools"
    # Otherwise, we stop (reply to the user)
    return END


# 4. Build the Graph
def build_agent():
    # Initialize the Tavily search tool inside build_agent to avoid early error
    search_tool = TavilySearchResults(max_results=3)
    tools = [search_tool]
    tool_node = ToolNode(tools)

    workflow = StateGraph(AgentState)
    
    # Add nodes
    # Use a lambda to pass tools to call_model
    workflow.add_node("agent", lambda state: call_model(state, tools))
    workflow.add_node("tools", tool_node)
    
    # Define the edges
    workflow.add_edge(START, "agent")
    
    # Add conditional edge from agent to tools or END
    workflow.add_conditional_edges(
        "agent",
        should_continue,
    )
    
    # After tools are called, go back to the agent to summarize
    workflow.add_edge("tools", "agent")
    
    return workflow.compile()


# 5. Run the Agent
if __name__ == "__main__":
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Please set your GOOGLE_API_KEY in the .env file.")
    elif not os.environ.get("TAVILY_API_KEY"):
        print("Please set your TAVILY_API_KEY in the .env file to enable search.")
    else:
        agent = build_agent()
        print("Agent is ready with search capabilities! Type 'quit' or 'exit' to stop.")
        
        while True:
            user_input = input("You: ")
            if user_input.lower() in ["quit", "exit"]:
                break
            
            initial_state = {"messages": [HumanMessage(content=user_input)]}
            
            print("Agent is thinking...")
            # Using stream to show progress and capture the final state
            final_state = None
            for chunk in agent.stream(initial_state, stream_mode="values"):
                final_state = chunk
            
            # Print the final response from the last state chunk
            if final_state and "messages" in final_state:
                last_msg = final_state['messages'][-1]
                content = last_msg.content
                if isinstance(content, list):
                    # Handle multimodal or list-based content
                    text_parts = [part['text'] for part in content if part.get('type') == 'text']
                    print(f"Agent: {' '.join(text_parts)}")
                else:
                    print(f"Agent: {content}")
            
            print("-" * 50)
