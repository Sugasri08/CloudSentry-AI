import os
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition
from agent.state import AgentState
from tools.investigation import inspect_cloudwatch_logs, search_previous_incidents, summarize_service_errors

TOOLS = [inspect_cloudwatch_logs, search_previous_incidents, summarize_service_errors]
SYSTEM_PROMPT = """
You are CloudSentry AI, a cloud incident investigation agent.
Investigate the reported incident using available tools. Decide which tools are useful.
Use CloudWatch tools to inspect actual AWS logs. Search previous investigations when relevant.
You may call tools more than once if evidence suggests another investigation step.
Never invent logs, metrics, incidents, or AWS state. Never claim a tool succeeded if it returned an error.
Separate observed evidence from hypotheses. If no logs are found, explain the limitation.
Never execute infrastructure changes. Recommend actions only; a human must approve them.
Finish with: INCIDENT SUMMARY, LIKELY ROOT CAUSE, SUPPORTING EVIDENCE,
SEVERITY, CONFIDENCE, RECOMMENDED ACTIONS, DATA LIMITATIONS.
"""

def build_agent():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to .env.")
    llm = ChatGroq(model=os.getenv("GROQ_MODEL","openai/gpt-oss-120b"),
                   api_key=key, temperature=0)
    model = llm.bind_tools(TOOLS)
    def call_agent(state: AgentState):
        messages = state["messages"]
        if not messages or messages[0].type != "system":
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        return {"messages":[model.invoke(messages)]}
    graph = StateGraph(AgentState)
    graph.add_node("agent", call_agent)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_edge(START,"agent")
    graph.add_conditional_edges("agent",tools_condition)
    graph.add_edge("tools","agent")
    return graph.compile()

agent = build_agent()
