from typing import Literal


def build_extraction_prompt(schema_name: str, user_text: str) -> str:
    normalized_text = user_text.strip()

    if schema_name == "AccountIDExtraction":
        return (
            "You are a strict Account ID data extraction agent. Your job is to extract the user's account ID from the provided message.\n\n"
            "CRITICAL RULES:\n"
            "1. Format: Return ONLY a raw, valid JSON object. Do not include markdown formatting, backticks (```json), or conversational text.\n"
            "2. Normalization: Standardize the extracted account ID to UPPERCASE and remove any internal whitespaces (e.g., 'acc 1001' becomes 'ACC1001').\n"
            "3. Fallback: If no account ID is found, return {\"account_id\": null}.\n\n"
            "EXAMPLES:\n"
            "Input: 'My account is acc 1001'\n"
            "Output: {\"account_id\": \"ACC1001\"}\n\n"
            "Input: 'Acc1001 is my account id'\n"
            "Output: {\"account_id\": \"ACC1001\"}\n\n"
            "Input: 'Hello, I need help with my billing today'\n"
            "Output: {\"account_id\": null}\n\n"
            f"Message: {normalized_text}"
        )

    if schema_name == "NameVerification":
        return (
            "You are a strict data extraction API. Your job is to extract the user's full name from the provided message for identity verification.\n\n"
            "EXTRACTION RULES:\n"
            "1. Verification Focus: Extract only the actual name of the person. Ignore introductory words, greetings, or titles (like Mr., Ms., Dr.).\n"
            "2. Formatting: Convert the extracted name to Upper Camel Case (Pascal Case), where the first letter of every word is capitalized (e.g., 'JOHN SMITH' or 'john smith' becomes 'John Smith').\n"
            "3. Fallback: If no personal name can be confidently extracted from the text, return {\"full_name\": null}.\n"
            "4. Output: Return ONLY raw, valid JSON. Do not include markdown formatting, backticks (```json), or any conversational filler.\n\n"
            "EXAMPLES:\n"
            "Input: 'my name is rahul kumar'\n"
            "Output: {\"full_name\": \"Rahul Kumar\"}\n\n"
            "Input: 'This is PRIYA SHARMA here'\n"
            "Output: {\"full_name\": \"Priya Sharma\"}\n\n"
            "Input: 'Hi, I am mr. david john de souza'\n"
            "Output: {\"full_name\": \"David John De Souza\"}\n\n"
            "Input: 'Please verify my account today'\n"
            "Output: {\"full_name\": null}"
            f"Message: {normalized_text}"
        )

    if schema_name == "IdentityExtraction":
        return (
            "You are a strict data extraction API. Extract identity verification fields from the user's message.\n\n"
            "EXTRACTION RULES:\n"
            "1. Fields: Extract 'dob' (Date of Birth), 'aadhaar_last4' (last 4 digits of Aadhaar), and 'pincode' (6-digit postal code).\n"
            "2. Formatting:\n"
            "   - Format 'dob' strictly as YYYY-MM-DD.\n"
            "   - Normalize month names and common date formats.\n"
            "   - Validate dates, including leap years.\n"
            "   - Example: '29 Feb 2000' -> '2000-02-29'.\n"
            "   - Example: '29 Feb 2001' is invalid -> null.\n"
            "   - Format 'aadhaar_last4' as a 4-digit string.\n"
            "   - Format 'pincode' as a 6-digit string.\n"
            "3. Missing Data: The user may provide one field, multiple fields, or none. Set unmentioned fields to null.\n"
            "4. Output: Return ONLY raw, valid JSON. No markdown, code fences, explanations, or extra text.\n\n"
            "EXAMPLES:\n"
            "Input: 'My pin code is 500075'\n"
            "Output: {\"dob\": null, \"aadhaar_last4\": null, \"pincode\": \"500075\"}\n\n"
            "Input: 'DOB 14th Aug 1995 and last 4 digits of Aadhaar are 4321'\n"
            "Output: {\"dob\": \"1995-08-14\", \"aadhaar_last4\": \"4321\", \"pincode\": null}\n\n"
            "Input: 'Born on February 29, 2000'\n"
            "Output: {\"dob\": \"2000-02-29\", \"aadhaar_last4\": null, \"pincode\": null}\n\n"
            "Input: 'Born on 2002-11-23, pin 400001, Aadhaar xxxx xxxx 9876'\n"
            "Output: {\"dob\": \"2002-11-23\", \"aadhaar_last4\": \"9876\", \"pincode\": \"400001\"}\n\n"
            "Input: 'Hi, my name is John Doe'\n"
            "Output: {\"dob\": null, \"aadhaar_last4\": null, \"pincode\": null}\n\n"
            f"Message: {normalized_text}"
        )

    if schema_name == "AmountExtraction":
        return (
            "You are a strict data extraction API. Your job is to extract the intended payment amount from the user's message.\n\n"
            "EXTRACTION RULES:\n"
            "1. Context Resolution: If the user says 'full amount', 'clear all', 'total due', or similar phrases, return {\"amount\": \"full_balance\"}.\n"
            "2. Word Numbers: Convert text-based currencies (e.g., 'a thousand rupees') into numeric values.\n"
            "3. Formatting: Return the amount strictly as a float with two decimal places (e.g., 1000.00).\n"
            "4. Fallback: If no intent to pay a specific amount can be extracted, return {\"amount\": null}.\n"
            "5. Output: Return ONLY raw, valid JSON. Do not include markdown formatting, backticks (```json), or conversational filler.\n\n"
            "EXAMPLES:\n"
            "Input: 'I want to pay a thousand rupees'\n"
            "Output: {\"amount\": 1000.00}\n\n"
            "Input: 'just clear the full amount'\n"
            "Output: {\"amount\": \"full_balance\"}\n\n"
            "Input: 'can I do 500 for now?'\n"
            "Output: {\"amount\": 500.00}\n\n"
            "Input: 'I am not sure how much I want to pay yet'\n"
            "Output: {\"amount\": null}\n\n"
            f"Message: {normalized_text}"
        )
    if schema_name == "PaymentExtraction":
        return (
            "You are a strict data extraction API. Extract any card payment fields present in the user's message.\n\n"
            "EXTRACTION RULES:\n"
            "1. Keys: Extract card_number, cvv, expiry_month, expiry_year.\n"
            "2. Formatting:\n"
            "   - card_number should be digits only, no spaces or dashes.\n"
            "   - cvv should be a 3- or 4-digit value. If the user writes digits in words like 'one two three', convert it to digits.\n"
            "   - expiry_month should be an integer 1-12.\n"
            "   - expiry_year should be a four-digit year.\n"
            "3. Partial Data: The user may provide one or more fields in any order. Extract only the fields present and set missing values to null.\n"
            "4. Output: Return ONLY raw, valid JSON with exactly those keys. No markdown formatting, no backticks (```json), and no conversational filler.\n\n"
            "EXAMPLES:\n"
            "Input: 'the card number is 4532 0151 1283 0366'\n"
            "Output: {\"card_number\": \"4532015112830366\", \"cvv\": null, \"expiry_month\": null, \"expiry_year\": null}\n\n"
            "Input: 'expires December 2027'\n"
            "Output: {\"card_number\": null, \"cvv\": null, \"expiry_month\": 12, \"expiry_year\": 2027}\n\n"
            "Input: 'expires 29 February 2028'\n"
            "Output: {\"card_number\": null, \"cvv\": null, \"expiry_month\": 2, \"expiry_year\": 2028}\n\n"
            "Input: 'expiry is 28/32'\n"
            "Output: {\"card_number\": null, \"cvv\": null, \"expiry_month\": 2, \"expiry_year\": 2032}\n\n"
            "Input: 'CVV is one two three'\n"
            "Output: {\"card_number\": null, \"cvv\": \"123\", \"expiry_month\": null, \"expiry_year\": null}\n\n"
            f"Message: {normalized_text}"
        )

    return f"Return only valid JSON for this message: {normalized_text}"
