from pathlib import Path
from typing import TypedDict
from langgraph.graph import StateGraph, END

from src.tiger_gateway_client import call_llm
from src.sql_tools import run_select

ROOT_DIR = Path(__file__).resolve().parents[1]
SCHEMA_REF_PATH = ROOT_DIR / "database" / "schema_reference.md"
EVIDENCE_DIR = ROOT_DIR / "evidence"


def load_schema_reference() -> str:
    if SCHEMA_REF_PATH.exists():
        return SCHEMA_REF_PATH.read_text(encoding="utf-8")
    return "Schema reference file not found."


class AgentState(TypedDict):
    question: str
    context: str
    is_valid_intent: bool
    sql: str
    rows: list
    answer: str
    error: str
    attempts: int


def validate_intent_node(state: AgentState) -> dict:
    schema_ref = load_schema_reference()

    system_prompt = f"""You are a query classifier for a Retail SQL Database Agent.

Determine if the user's question asks for business data from our database tables (`stores`, `products`, `customers`, `sales_transactions`, `returns`) or builds upon previous conversation history.

RULES:
- Respond with EXACTLY 'VALID' if the query asks about store sales, revenue, products, categories, orders, customers, returns, or follow-ups to prior queries.
- Respond with EXACTLY 'INVALID' if the query is strictly non-retail (e.g. general math, jokes, weather, recipes, personal advice).

SCHEMA REFERENCE:
{schema_ref}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"Context:\n{state.get('context', 'None')}\n\nQuestion: {state['question']}",
        },
    ]

    try:
        decision = call_llm(messages, stream=False).strip().upper()
        if "VALID" in decision and "INVALID" not in decision:
            return {"is_valid_intent": True, "error": "", "attempts": 0}
        return {"is_valid_intent": False, "error": ""}
    except Exception as e:
        return {"is_valid_intent": False, "error": f"Validation Error: {str(e)}"}


def funny_reply_node(state: AgentState) -> dict:
    system_prompt = """You are a humorous retail SQL agent.
The user asked an off-topic question. Write a short, witty refusal explaining that your brain only runs on SQL SELECT queries and retail metrics (2 sentences)."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Off-topic question: {state['question']}"},
    ]

    try:
        print("\nAgent Response: ", end="", flush=True)
        funny_message = call_llm(messages, stream=True).strip()
        print()
        return {"answer": funny_message}
    except Exception:
        msg = (
            "🤖 Beep boop! My brain only processes retail sales tables and SQL queries!"
        )
        print(f"\nAgent Response: {msg}\n")
        return {"answer": msg}


def generate_sql_node(state: AgentState) -> dict:
    """Generates MySQL SELECT query with general fuzzy and flexible text matching."""
    schema_ref = load_schema_reference()
    current_attempts = state.get("attempts", 0) + 1

    error_context = ""
    if state.get("error"):
        error_context = (
            f"\n\nCRITICAL FIX REQUIRED (Attempt {current_attempts}):\n"
            f"Previous query failed: {state['error']}\nFix the SQL syntax or columns."
        )

    system_prompt = f"""You are an expert MySQL Data Analyst Agent for a retail database.
Translate the user question into a SINGLE valid MySQL SELECT query.

DATABASE SCHEMA REFERENCE:
{schema_ref}

FLEXIBLE MATCHING PRINCIPLES:
User inputs in natural language often contain minor variations, missing symbols (like hyphens), typos, or case differences compared to strict primary keys or database strings.
- Apply defensive string matching techniques (such as using wildcard `LIKE`, stripping non-alphanumeric characters with `REPLACE()`, or checking both raw and normalized variations) when filtering string columns or IDs.
- Ensure queries are robust so that inputs like 'c0001', 'C-0001', 'delhi superstore', or 'in store' match their corresponding database values seamlessly.

CRITICAL RULES:
1. Return ONLY raw SQL. Do NOT wrap in markdown code blocks (no ```sql).
2. Generate ONLY read-only SELECT statements.
3. Use exact table and column names from the schema reference.{error_context}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"Conversation History:\n{state.get('context', 'None')}\n\nCurrent Question: {state['question']}",
        },
    ]

    try:
        # stream=False keeps background query generation clean
        sql = call_llm(messages, stream=False).strip()

        # PRINT QUERY ATTEMPT LIVE TO TERMINAL
        print(f"\n[Attempt {current_attempts}] Generated SQL:\n{sql}\n")

        return {"sql": sql, "error": "", "attempts": current_attempts}
    except Exception as e:
        return {
            "sql": "",
            "error": f"LLM Generation Error: {str(e)}",
            "attempts": current_attempts,
        }


def execute_sql_node(state: AgentState) -> dict:
    """Executes SQL query against MySQL. If syntax fails, sets state['error']."""
    try:
        rows = run_select(state["sql"])
        return {"rows": rows, "error": ""}
    except Exception as e:
        # Sets the execution error string in state to trigger retry loop
        return {"rows": [], "error": str(e)}


def summarize_node(state: AgentState) -> dict:
    if state.get("error"):
        msg = f"Unable to execute a valid SQL query after {state.get('attempts', 3)} attempts. Error: {state['error']}"
        print(f"\nAgent Response: {msg}\n")
        return {"answer": msg}

    rows = state.get("rows", [])
    if not rows:
        msg = "No matching records were found in the database for your query."
        print(f"\nAgent Response: {msg}\n")
        return {"answer": msg}

    system_prompt = """You are a retail business intelligence assistant.
Analyze the provided query results and write a clear, concise natural language summary. Ground it strictly in returned data rows."""

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"Question: {state['question']}\nReturned Data ({len(rows)} rows): {str(rows[:20])}",
        },
    ]

    try:
        print("\nAgent Response: ", end="", flush=True)
        summary = call_llm(messages, stream=True).strip()
        print()

        existing_context = state.get("context", "")
        new_turn = (
            f"\nUser: {state['question']}\nSQL: {state['sql']}\nSummary: {summary}\n"
        )
        updated_context = (existing_context + new_turn).strip()

        return {"answer": summary, "context": updated_context}
    except Exception as e:
        return {"answer": f"Summary error: {str(e)}"}


def route_after_intent(state: AgentState) -> str:
    if state.get("is_valid_intent"):
        return "is_valid_intent"
    return "is_invalid_intent"


def route_after_execution(state: AgentState) -> str:
    """Conditional Edge: Routes to 'summarize' if successful, or loops back to 'retry_sql' if error occurs."""
    if not state.get("error"):
        return "query_success"

    max_allowed_attempts = 3
    current_attempts = state.get("attempts", 0)

    if current_attempts < max_allowed_attempts:
        print(f"⚠️ Query execution failed: {state.get('error')}")
        print(
            f"Retrying SQL generation... (Attempt {current_attempts} of {max_allowed_attempts})"
        )
        return "retry_sql"

    print(f"❌ Reached maximum retry attempts ({max_allowed_attempts}). Stopping loop.")
    return "max_retries_reached"


def build_graph(checkpointer):
    workflow = StateGraph(AgentState)

    workflow.add_node("validate_intent", validate_intent_node)
    workflow.add_node("funny_reply", funny_reply_node)
    workflow.add_node("generate_sql", generate_sql_node)
    workflow.add_node("execute_sql", execute_sql_node)
    workflow.add_node("summarize", summarize_node)

    workflow.set_entry_point("validate_intent")

    workflow.add_conditional_edges(
        "validate_intent",
        route_after_intent,
        {"is_valid_intent": "generate_sql", "is_invalid_intent": "funny_reply"},
    )

    workflow.add_edge("funny_reply", END)
    workflow.add_edge("generate_sql", "execute_sql")

    # Retry Edge Mapping
    workflow.add_conditional_edges(
        "execute_sql",
        route_after_execution,
        {
            "query_success": "summarize",
            "retry_sql": "generate_sql",
            "max_retries_reached": "summarize",
        },
    )

    workflow.add_edge("summarize", END)

    compiled_graph = workflow.compile(checkpointer=checkpointer)
    save_graph_image(compiled_graph)
    return compiled_graph


def save_graph_image(compiled_graph):
    EVIDENCE_DIR.mkdir(exist_ok=True)
    image_path = EVIDENCE_DIR / "architecture_diagram.png"
    try:
        png_data = compiled_graph.get_graph().draw_mermaid_png()
        image_path.write_bytes(png_data)
    except Exception:
        mermaid_text = compiled_graph.get_graph().draw_mermaid()
        (EVIDENCE_DIR / "architecture_diagram.md").write_text(
            f"```mermaid\n{mermaid_text}\n```", encoding="utf-8"
        )
