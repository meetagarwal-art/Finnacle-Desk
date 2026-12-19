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

# Project root is the parent of the finnacle_mcp_server directory
PROJECT_ROOT = Path(__file__).parent.parent


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


def _employee_exists(employee_id: str) -> bool:
    """Check if the employee_id exists in data/employees.csv.

    Returns True if found, False otherwise. Logs errors to stderr if the file is missing.
    """
    employees_file = PROJECT_ROOT / "data" / "employees.csv"
    try:
        with open(employees_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["employee_id"] == employee_id:
                    return True
        return False
    except FileNotFoundError:
        logger.error("employees.csv not found at %s", employees_file)
        return False
    except Exception as e:
        logger.error("Error reading employees.csv: %s", e)
        return False


def _load_claims_for(employee_id: str) -> list[dict]:
    """Load expense claims for the given employee_id from data/expense_claims.csv.

    Returns a list of claim dictionaries, sorted by submitted_on descending (newest first).
    Returns an empty list if the file is not found or on error.
    """
    claims_file = PROJECT_ROOT / "data" / "expense_claims.csv"
    try:
        with open(claims_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            claims = []
            for row in reader:
                if row["employee_id"] == employee_id:
                    # Convert amount from string to int
                    claim = dict(row)
                    claim["amount"] = int(claim["amount"])
                    claims.append(claim)

        # Sort by submitted_on descending (newest first)
        claims.sort(key=lambda c: c["submitted_on"], reverse=True)
        return claims
    except FileNotFoundError:
        logger.error("expense_claims.csv not found at %s", claims_file)
        return []
    except Exception as e:
        logger.error("Error reading expense_claims.csv: %s", e)
        return []


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """Empty input model: get_my_expense_claims takes no arguments."""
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
    """Get the expense claims of the employee who is asking.

    Input: None. This tool takes no arguments.

    Returns: A JSON list of expense claims for the employee who is asking, sorted by submission date
    (newest first). Each claim includes these fields:
    - claim_id: the claim's unique identifier (e.g., "EXP-0033")
    - employee_id: the employee who submitted the claim (e.g., "E017")
    - expense_date: the date of the expense in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: the vendor or merchant name (e.g., "The Bay Leaf")
    - category: the expense category (e.g., "client_entertainment", "meal", "local_conveyance")
    - amount: the expense amount in rupees, as a number (e.g., 4200)
    - status: the claim's status (e.g., "pending", "approved")
    - decided_by: who approved or rejected the claim, or empty string if pending (e.g., "AUTO-001" or "")
    - submitted_on: the date the claim was submitted, in YYYY-MM-DD format (e.g., "2026-12-08")

    Returns an empty list [] if the employee has no claims or if the employee ID is not found.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("Cannot retrieve claims: asker not identified")

    logger.info("get_my_expense_claims called by %s", asker_id)

    # Validate that the employee exists
    if not _employee_exists(asker_id):
        return json.dumps([])

    # Load and return the employee's claims
    claims = _load_claims_for(asker_id)
    return json.dumps(claims, ensure_ascii=False)
