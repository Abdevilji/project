from .graph import compiled_graph

# =====================================================================
# Mandatory Evaluation Interface Specification
# =====================================================================
class Agent:
    def __init__(self):
        self.graph = compiled_graph
        # Standard configuration thread context required for multi-turn LangGraph mapping
        self.config = {"configurable": {"thread_id": "eval_session_thread_001"}}
        self._has_started = False
        
        # Initialize default runtime states on startup
        self.graph.update_state(
            self.config,
            {
                "current_step": "get_account",
                "verification_retries": 0,
                "account_data": None,
                "agent_response": "Hello! Please share your account ID to get started."
            }
        )

    def _active_node(self) -> str | None:
        current_step = self.graph.get_state(self.config).values.get("current_step", "get_account")
        if current_step == "get_account":
            return "extract_account"
        if current_step == "verify_name":
            return "verify_name"
        if current_step == "verify_secondary":
            return "verify_secondary"
        if current_step == "collect_amount":
            return "collect_amount"
        if current_step == "collect_payment":
            return "collect_payment"
        if current_step == "terminated_failure":
            return "terminated_failure"
        if current_step == "completed":
            return "completed"
        return None

    def next(self, user_input: str) -> dict:
        """Process one conversational multi-turn invocation step deterministically."""
        if not self._has_started:
            self._has_started = True
            current_values = self.graph.get_state(self.config).values
            return {
                "message": current_values.get("agent_response", "Hello! Please share your account ID to get started.")
            }
        self.graph.update_state(self.config, {"user_input": user_input})
        active_node = self._active_node()
        if active_node is None:
            current_values = self.graph.get_state(self.config).values
            return {"message": current_values.get("agent_response", "An internal system error occurred.")}

        self.graph.invoke(None, self.config, interrupt_after=active_node)
        current_values = self.graph.get_state(self.config).values
        
        return {
            "message": current_values.get("agent_response", "An internal system error occurred.")
        }