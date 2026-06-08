from typing import Dict, Any, Optional
from typing_extensions import TypedDict

class AgentState(TypedDict):
    """The complete internal schema tracking the conversation state."""
    user_input: str               # The raw string text from the user turn
    agent_response: str           # The textual response computed for the user
    current_step: str             # Current machine phase: 'get_account', 'verify_name', etc.
    verification_retries: int     # Tracks failed identification attempts
    account_data: Optional[Dict[str, Any]]  # Untouched backend account record dictionary
    payment_amount: Optional[float]  # Amount selected by the user for payment
    partial_payment: Optional[Dict[str, Any]]  # Collected card detail fields for payment processing