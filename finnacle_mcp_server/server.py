"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Retrieve the authenticated employee's expense claims.

    Input: NONE. This tool takes no parameters. The employee is identified automatically
    from the request metadata set by the system.

    Returns: a JSON list of the employee's expense claims, newest first by expense_date.
    Each claim has nine fields:
    - claim_id (string): unique claim identifier, for example "EXP-0033"
    - employee_id (string): employee identifier, for example "E017"
    - expense_date (string): date of the expense in YYYY-MM-DD format, for example "2026-12-07"
    - vendor (string): where the expense occurred, for example "The Bay Leaf"
    - category (string): expense type, for example "client_entertainment"
    - amount (number): expense amount in rupees, for example 4200
    - status (string): claim status, for example "pending" or "approved"
    - decided_by (string): who approved or rejected, may be empty for pending claims
    - submitted_on (string): date claim was submitted in YYYY-MM-DD format, for example "2026-12-08"

    Returns an empty list [] if the employee has no claims.
    """
    # Step 4: Get and validate the asker
    asker_id = asker_id_from(ctx)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    if asker_id is None:
        raise ValueError("No asker identified. The request metadata must include asker_id.")
    
    # Step 5: Read the CSV file with error handling
    csv_path = Path("data/expense_claims.csv")
    try:
        with open(csv_path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            
            # Step 6: Filter and process claims
            claims = []
            for row in reader:
                if row["employee_id"] == asker_id:
                    claim = {
                        "claim_id": row["claim_id"],
                        "employee_id": row["employee_id"],
                        "expense_date": row["expense_date"],
                        "vendor": row["vendor"],
                        "category": row["category"],
                        "amount": int(row["amount"]),
                        "status": row["status"],
                        "decided_by": row["decided_by"],
                        "submitted_on": row["submitted_on"],
                    }
                    claims.append(claim)
    except FileNotFoundError:
        raise FileNotFoundError(f"Expense claims data file not found at {csv_path}")
    
    # Step 7: Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Step 8: Return as JSON
    return json.dumps(claims, ensure_ascii=False)

