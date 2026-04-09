import os
from dotenv import load_dotenv
load_dotenv()
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool

@tool
def my_tool(query: str) -> str:
    """Mock tool"""
    return "Mock data for " + query

class AgentExecutorWrapper:
    def __init__(self, agent):
        self.agent = agent

    def invoke(self, inputs):
        messages = inputs.get("chat_history", []) + [{"role": "user", "content": inputs["input"]}]
        res = self.agent.invoke({"messages": messages})
        return {"output": res["messages"][-1].content}

llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0)
agent = create_agent(model=llm, tools=[my_tool], system_prompt="You are a helpful assistant.")
wrapper = AgentExecutorWrapper(agent)

print("Invoking wrapper...")
res = wrapper.invoke({"input": "What is the mock data for test_query?"})
print("Result:", res)
