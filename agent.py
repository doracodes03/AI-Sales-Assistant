import os
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

@tool
def company_research(query: str) -> str:
    """
    Search the web for company overview, recent news, and market position.
    Use this to gather context about the target company.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key or api_key == "your_tavily_api_key_here":
        return "Error: TAVILY_API_KEY is missing or invalid."
    
    try:
        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, search_depth="advanced")
        return json.dumps(response.get("results", []))
    except Exception as e:
        return f"Error during search: {str(e)}"

@tool
def generate_growth_metrics(company_info: str, product_name: str) -> str:
    """
    Estimate business impact of a product for a given company.
    Returns JSON formatted metrics: Before/After for Efficiency, Revenue, and Customer Insights.
    """
    # Simple tool utilizing a sub-chain or direct LLM call
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-pro", temperature=0)
    prompt = f"""
    Given the company {company_info} and the product '{product_name}', estimate realistic performance impact metrics.
    Output ONLY valid JSON formatted perfectly like this example:
    {{"Categories": ["Efficiency", "Revenue", "Customer Insights", "Cost Reduction"], "Before": [50, 60, 45, 80], "After": [85, 85, 90, 40]}}
    """
    response = llm.invoke(prompt).content
    # Clean possible markdown format
    if response.startswith("```json"):
        response = response[7:-3]
    return response.strip()

def get_agent_executor():
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-pro", temperature=0.2)
    tools = [company_research, generate_growth_metrics]
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a top-tier Sales Intelligence AI Agent.
Your process:
1. Research the given company using `company_research`.
2. Extract operational challenges and business gaps (Pain Point Detection).
3. Align the given product features with those pain points (Product Alignment).
4. Use `generate_growth_metrics` to get quantitative impact data for the dashboard.
5. Generate a personalized sales pitch with a problem statement, solution mapping, and CTA.

Whenever you generate qualitative analysis (challenges, pitch), do so explicitly in your final answer so the UI can parse it.
Always rely on the chat history to converse naturally with the user afterwards."""),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True)
