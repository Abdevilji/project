from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from .state import AgentState
from .nodes import (
    node_amount_extraction,
    node_extract_account,
    node_verify_name,
    node_verify_secondary,
    node_collect_payment,
    node_terminated_failure,
    node_completed,
)


def router(state: AgentState) -> str:
    """Evaluates the state machine step to route the execution turn dynamically."""
    step = state.get("current_step", "get_account")
    if step == "get_account":
        return "extract_account"
    elif step == "verify_name":
        return "verify_name"
    elif step == "verify_secondary":
        return "verify_secondary"
    elif step == "collect_amount":
        return "collect_amount"
    elif step == "collect_payment":
        return "collect_payment"
    elif step == "terminated_failure":
        return "terminated_failure"
    elif step == "completed":
        return "completed"
    return END


# Build Graph Topography
builder = StateGraph(AgentState)

builder.add_node("extract_account", node_extract_account)
builder.add_node("verify_name", node_verify_name)
builder.add_node("verify_secondary", node_verify_secondary)
builder.add_node("collect_amount", node_amount_extraction)
builder.add_node("collect_payment", node_collect_payment)
builder.add_node("terminated_failure", node_terminated_failure)
builder.add_node("completed", node_completed)

builder.set_conditional_entry_point(router)
builder.add_conditional_edges("extract_account", router)
builder.add_conditional_edges("verify_name", router)
builder.add_conditional_edges("verify_secondary", router)
builder.add_conditional_edges("collect_amount", router)
builder.add_conditional_edges("collect_payment", router)
builder.add_edge("terminated_failure", END)
builder.add_edge("completed", END)

# In-Memory Checkpointer preserves structural parameters between independent .next() invokes
memory = MemorySaver()
compiled_graph = builder.compile(checkpointer=memory)
