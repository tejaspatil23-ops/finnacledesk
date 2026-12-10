"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Step 1: Pattern matches E followed by 3 or 4 digits, case-insensitive
STAFF_ID_PATTERN = re.compile(r'\bE\d{3,4}\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2: Find all staff IDs in the text
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Convert to uppercase for consistent comparison
    found_ids = [id.upper() for id in found_ids]
    
    # If no IDs found, allow
    if not found_ids:
        return None
    
    # Check if any ID differs from the asker's
    asker_id_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id != asker_id_upper:
            # Another employee's ID found - refuse without repeating it
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # All IDs match the asker's own - allow
    return None
