import sqlite3
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from backend.config import CHECKPOINT_PATH
from backend import agents

class IncidentState(TypedDict, total=False):
    thread_id: str
    description: str
    investigation: dict[str, Any]
    diagnosis: dict[str, Any]
    recovery_plan: list[str]
    execution: dict[str, Any]
    verification: dict[str, Any]

def node_investigate(state: IncidentState):
    return {"investigation": agents.investigate(state["description"])}

def node_diagnose(state: IncidentState):
    return {"diagnosis": agents.diagnose(state["description"], state["investigation"])}

def node_plan(state: IncidentState):
    return {"recovery_plan": agents.plan_recovery(state["diagnosis"], state["investigation"])}

def node_execute(state: IncidentState):
    return {"execution": agents.execute_recovery(state["recovery_plan"])}

def node_verify(state: IncidentState):
    return {"verification": agents.verify_recovery(state["investigation"], state["execution"])}

def build_graph():
    CHECKPOINT_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(CHECKPOINT_PATH), check_same_thread=False)
    checkpointer = SqliteSaver(connection)
    checkpointer.setup()
    builder = StateGraph(IncidentState)
    builder.add_node("investigate", node_investigate)
    builder.add_node("diagnose", node_diagnose)
    builder.add_node("plan", node_plan)
    builder.add_node("execute", node_execute)
    builder.add_node("verify", node_verify)
    builder.add_edge(START, "investigate")
    builder.add_edge("investigate", "diagnose")
    builder.add_edge("diagnose", "plan")
    builder.add_edge("plan", "execute")
    builder.add_edge("execute", "verify")
    builder.add_edge("verify", END)
    return builder.compile(checkpointer=checkpointer, interrupt_before=["execute"])

incident_graph = build_graph()

def run_incident(thread_id: str, description: str):
    config = {"configurable": {"thread_id": thread_id}}
    result = incident_graph.invoke(
        {"thread_id": thread_id, "description": description},
        config=config
    )
    return result

def resume_incident(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    return incident_graph.invoke(None, config=config)
