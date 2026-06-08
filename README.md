# Payment Agent CLI

A lightweight Python CLI agent for account verification and card payment collection. The agent uses a deterministic step-by-step flow with LangGraph-driven nodes and Gemini-powered extraction prompts.

## Features

- Account ID extraction and lookup
- Strict full-name verification
- Secondary identity verification via DOB, Aadhaar last 4, or pincode
- Payment amount extraction including full balance option
- Incremental card payment collection with expiry normalization
- CLI interface via `main.py`

## Requirements

- Python 3.12 or newer
- A Gemini API key for the extraction backend

## Setup

1. Clone the repository and change into the project folder:

   ```powershell
   cd C:\Users\ABHISHEK SINGH\OneDrive\Desktop\project
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the required dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Configure your Gemini API key.

   Create a `.env` file in the project root with:

   ```text
   GEMINI_API_KEY=your_api_key_here
   ```

## Running the Project

Start the CLI agent with `uv`:

```powershell
uv run .\main.py
```

If you do not have `uv` installed, you can also run the agent directly:

```powershell
python main.py
```

## Using the CLI

- The agent starts by asking for your account ID.
- Follow prompts for name verification and secondary identity proof.
- Provide a payment amount or choose to clear the full balance.
- Enter card details when requested:
  - Card Number
  - CVV
  - Expiry (MM/YY or MM/YYYY)

Example flow:

```text
Agent: Hello! Please share your account ID to get started.
You: my account id is ACC1001
Agent: Thank you. To verify your identity, what is your full name?
You: Rahul Singh
Agent: For security, please provide either your Date of Birth (YYYY-MM-DD), the last 4 digits of your Aadhaar, or your Pincode.
You: 1990-05-12
Agent: Identity verified successfully. Your outstanding balance is ₹1,234.56. How much would you like to pay today?
You: full amount
Agent: You have chosen to clear your full balance amount ₹1,234.56. Please provide your card details in the following format: Card Number, CVV, Expiry.
You: 4532 0151 1283 0366, 123, 12/27
Agent: Payment successful! Transaction ID: MOCK-ACC1001-123456. Thank you for your payment.
```

## Notes

- If Gemini quota or API issues occur, the agent may fail during extraction. Ensure `GEMINI_API_KEY` is valid and the project has enough quota.
- The agent is currently designed for deterministic, step-by-step verification and payment collection.
- The code uses `app/cli.py`, `app/agent.py`, and `app/graph.py` for the runtime flow.

## Troubleshooting

- If you see `ModuleNotFoundError`, verify the virtual environment is activated.
- If the agent fails to parse expiry dates, provide expiry values as `MM/YY`, `MM/YYYY`, or a full date like `29 February 2028`.
- For Gemini errors, check your `.env` and API quota.
