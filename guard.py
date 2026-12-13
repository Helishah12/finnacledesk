"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match staff IDs: E or e, followed by 3 or 4 digits, as whole words
    pattern = r"\b[eE]\d{3,4}\b"
    found_ids = re.findall(pattern, text)
    
    # Normalize to uppercase for comparison
    found_ids_upper = [id.upper() for id in found_ids]
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's ID
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    return None
