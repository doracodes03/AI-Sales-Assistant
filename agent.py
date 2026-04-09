import os
import json
from dotenv import load_dotenv

from langchain_mistralai import ChatMistralAI
from langchain.agents import create_agent
from langchain_core.tools import tool
from tavily import TavilyClient

class AgentExecutorWrapper:
    def __init__(self, agent):
        self.agent = agent

    def invoke(self, inputs):
        messages = inputs.get("chat_history", []) + [{"role": "user", "content": inputs["input"]}]
        res = self.agent.invoke({"messages": messages})
        content = res["messages"][-1].content
        
        # Gemini often returns a list of blocks like [{"type": "text", "text": "..."}]
        if isinstance(content, list):
            text_parts = [block.get("text", "") for block in content if isinstance(block, dict) and "text" in block]
            output_text = "\n".join(text_parts) if text_parts else str(content)
        else:
            output_text = str(content)
            
        return {"output": output_text}

load_dotenv(override=True)

@tool
def company_research(query: str) -> str:
    """
    Search the web for company overview, recent news, and market position.
    Use this to gather context about the target company.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Error: TAVILY_API_KEY is missing."
    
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
    # Updated to Mistral
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0, max_retries=5)
    prompt = f"""
    Given the company {company_info} and the product '{product_name}', estimate realistic performance impact metrics.
    Output ONLY valid JSON formatted perfectly like this example:
    {{"Categories": ["Efficiency", "Revenue", "Customer Insights", "Cost Reduction"], "Before": [50, 60, 45, 80], "After": [85, 85, 90, 40]}}
    """
    response = llm.invoke(prompt).content
    
    # Handle potential markdown code blocks in response
    clean_response = response.replace("```json", "").replace("```", "").strip()
    return clean_response

def get_agent_executor():
    # Updated to Mistral to avoid Gemini quota limits
    llm = ChatMistralAI(model="mistral-large-latest", temperature=0.2, max_retries=5)
    tools = [company_research, generate_growth_metrics]
    
    system_prompt = """You are a top-tier Sales Intelligence AI Agent.
        Your process:
        1. Research the given company using `company_research`.
        2. Extract operational challenges and business gaps.
        3. Align the given product features with those pain points.
        4. Use `generate_growth_metrics` to get quantitative impact data for the dashboard.
        5. Generate a personalized sales pitch.
        
        Whenever you generate qualitative analysis, do so explicitly in your final answer.
        Always rely on the chat history to converse naturally with the user."""
    
    agent = create_agent(model=llm, tools=tools, system_prompt=system_prompt)
    return AgentExecutorWrapper(agent)
