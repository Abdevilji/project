import requests
from pydantic import BaseModel, Field
from typing import Optional, Union, Literal
from .state import AgentState
from .utils.expiry_util import parse_expiry
from .utils.llm_response_util import llmtoolcall, parse_llm_json_response
from .utils.prompts import build_extraction_prompt

BASE_URL = "https://se-payment-verification-api.service.external.usea2.aws.prodigaltech.com/"

# =====================================================================
# Pydantic Schemas for Clean Structured LLM Extractions
# =====================================================================
class AccountIDExtraction(BaseModel):
    account_id: Optional[str] = Field(None, description="Extracted account ID, e.g., ACC1001")

class NameVerification(BaseModel):
    full_name: Optional[str] = Field(None, description="The full name extracted for verification purposes")
    
class IdentityExtraction(BaseModel):
    dob: Optional[str] = Field(None, description="Date of Birth explicitly formatted as YYYY-MM-DD")
    aadhaar_last4: Optional[str] = Field(None, description="Exactly the last 4 digits of the Aadhaar card")
    pincode: Optional[str] = Field(None, description="A 6-digit postal pincode")

class AmountExtraction(BaseModel):
    amount: Optional[Union[Literal["full_balance"], float]] = Field(
        None,
        description="The payment amount specified by the user, or 'full_balance' when the user wants to clear the full balance"
    )

class PaymentExtraction(BaseModel):
    card_number: Optional[str] = Field(None, description="Full numerical card string without spaces/dashes")
    cvv: Optional[str] = Field(None, description="Card security verification code")
    expiry: Optional[str] = Field(None, description="Card expiry in MM/YY or MM/YYYY format")
    expiry_month: Optional[int] = Field(None, description="Expiry month 1-12")
    expiry_year: Optional[int] = Field(None, description="Expiry year as four digits")

# =====================================================================
# Helper Extraction Engine Stub
# =====================================================================

def _llm_extraction(user_text: str, schema: BaseModel) -> BaseModel:
    prompt = build_extraction_prompt(schema.__name__, user_text)
    response_text = llmtoolcall(prompt, max_tokens=512, temperature=0.5)
    extracted_data = parse_llm_json_response(response_text)
    return schema(**extracted_data)




# =====================================================================
# Graph Node Definitions
# =====================================================================



def node_extract_account(state: AgentState) -> dict:
    """Extracts account ID and runs state-gated API lookup."""
    extracted = _llm_extraction(state["user_input"], AccountIDExtraction)
    account_id_response = extracted.account_id
    account_id = account_id_response.upper() if account_id_response else None

    response = None
    try:
        response = requests.post(f"{BASE_URL}api/lookup-account", json={"account_id": account_id}, timeout=10)
    except requests.RequestException:
        response = None

    if response is not None and response.status_code == 200:
        
        return {
            "account_data": response.json(),
            "agent_response": "Thank you. To verify your identity, what is your full name?",
            "current_step": "verify_name"
        }

    return {
        "agent_response": "I couldn't locate that account ID. Please verify the number and provide it again.",
        "current_step": "get_account"
    }

def node_verify_name(state: AgentState) -> dict:
    """Performs strict isolated Python verification on the account full name."""
    extracted = _llm_extraction(state["user_input"], NameVerification)
    provided_name = extracted.full_name
    
    target_name = state["account_data"].get("full_name")
    print(f"State data name: {target_name}, provided name: {provided_name}")
    
    # Strict matching rule enforcement - no fuzzy match, no case exceptions
    if provided_name != target_name:
        retries = state["verification_retries"] + 1
        if retries >= 3:
            return {"current_step": "terminated_failure"}
        return {
            "verification_retries": retries,
            "agent_response": f"The name provided does not match our records. Please try again. (Attempts remaining: {3 - retries})"
        }
        
    return {
        "agent_response": "Name confirmed. For security, please provide either your Date of Birth (YYYY-MM-DD), the last 4 digits of your Aadhaar, or your Pincode.",
        "current_step": "verify_secondary"
    }

def node_verify_secondary(state: AgentState) -> dict:
    """Strictly matches secondary credentials outside of the LLM context."""
    extracted = _llm_extraction(state["user_input"], IdentityExtraction)
    acc = state["account_data"]

    dob_match = extracted.dob == acc.get("dob")
    aadhaar_match = extracted.aadhaar_last4 == acc.get("aadhaar_last4")
    pincode_match = extracted.pincode == acc.get("pincode")

    if dob_match or aadhaar_match or pincode_match:
        balance = acc.get("balance", 0.0)
        return {
            "agent_response": f"Identity verified successfully. Your outstanding balance is ₹{balance:,.2f}. How much would you like to pay today?",
            "current_step": "collect_amount"
        }

    retries = state["verification_retries"] + 1
    if retries >= 3:
        return {"current_step": "terminated_failure"}

    return {
        "verification_retries": retries,
        "agent_response": f"Verification details do not match. Please re-enter your details. (Attempts remaining: {3 - retries})"
    }

def node_amount_extraction(state: AgentState) -> dict:
    """Extracts payment amount from user input."""
    extracted = _llm_extraction(state["user_input"], AmountExtraction)
    amount = extracted.amount

    if amount == "full_balance":
        total_balance = state["account_data"].get("balance", 0.0)
        return {
            "agent_response": f"You have chosen to clear your full balance amount ₹{total_balance:,.2f}. Please provide your card details in the following format: Card Number, CVV, Expiry.",
            "current_step": "collect_payment",
            "payment_amount": total_balance
        }

    if isinstance(amount, float):
        return {
            "agent_response": f"You have chosen to pay ₹{amount:,.2f}. Please provide your card details in the following format: Card Number, CVV, Expiry.",
            "current_step": "collect_payment",
            "payment_amount": amount
        }

    return {
        "agent_response": "I couldn't extract a valid payment amount. Please specify how much you would like to pay.",
        "current_step": "collect_amount"
    }
    
def node_collect_payment(state: AgentState) -> dict:
    """Processes card payment details incrementally and fires outbound transaction payload when complete."""
    extracted = _llm_extraction(state["user_input"], PaymentExtraction)
    acc = state["account_data"]
    partial = state.get("partial_payment", {}) or {}

    updated = {**partial}
    if extracted.card_number is not None:
        updated["card_number"] = extracted.card_number
    if extracted.cvv is not None:
        updated["cvv"] = extracted.cvv
    if extracted.expiry_month is not None:
        updated["expiry_month"] = extracted.expiry_month
    if extracted.expiry_year is not None:
        updated["expiry_year"] = extracted.expiry_year
    if extracted.expiry is not None and (updated.get("expiry_month") is None or updated.get("expiry_year") is None):
        month, year = parse_expiry(extracted.expiry)
        if month is not None and year is not None:
            updated["expiry_month"] = month
            updated["expiry_year"] = year

    state_updates = {"partial_payment": updated} if updated != partial else {}

    cardholder_name = acc.get("full_name")
    missing = [
        field for field in ("card_number", "cvv", "expiry_month", "expiry_year")
        if updated.get(field) is None
    ]

    if missing:
        if any(field.startswith("expiry") for field in missing):
            return {
                **state_updates,
                "agent_response": "Please provide your card expiry date.",
                "current_step": "collect_payment"
            }

        prompts = {
            "card_number": "card number",
            "cvv": "CVV",
        }
        return {
            **state_updates,
            "agent_response": f"Please provide your {prompts[missing[0]]}.",
            "current_step": "collect_payment"
        }

    payment_amount = state.get("payment_amount")
    if payment_amount is None:
        payment_amount = acc.get("balance", 0.0)

    payload = {
        "account_id": acc.get("account_id"),
        "amount": payment_amount,
        "payment_method": {
            "type": "card",
            "card": {
                "cardholder_name": cardholder_name,
                "card_number": updated.get("card_number"),
                "cvv": updated.get("cvv"),
                "expiry_month": updated.get("expiry_month"),
                "expiry_year": updated.get("expiry_year")
            }
        }
    }

    try:
        response = requests.post(f"{BASE_URL}api/process-payment", json=payload, timeout=10)
        res_data = response.json()

        if response.status_code == 200 and res_data.get("success"):
            return {
                **state_updates,
                "agent_response": f"Payment successful! Transaction ID: {res_data.get('transaction id')}. Thank you for your payment.",
                "current_step": "completed"
            }
        else:
            reason = res_data.get("error code", "declined")
            return {
                **state_updates,
                "agent_response": f"Payment processing failed due to: {reason.replace('_', ' ')}. Please provide valid card details to retry.",
                "current_step": "collect_payment"
            }
    except requests.RequestException:
        return {
            **state_updates,
            "agent_response": "An error occurred while processing your payment. Please try again later.",
            "current_step": "collect_payment"
        }

def node_terminated_failure(state: AgentState) -> dict:
    return {"agent_response": "Verification failed too many times. This session has been locked for security purposes.", "current_step": "end"}

def node_completed(state: AgentState) -> dict:
    return {"agent_response": "This session has been completed. Thank you and goodbye!", "current_step": "end"}