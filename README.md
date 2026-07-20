# Retail Natural Language SQL Agent

A conversational retail business intelligence assistant built with LangGraph, MySQL, and a Tiger AI Gateway LLM. The agent translates natural language questions into safe, read-only SQL queries, executes them against a retail database, and returns data-driven summaries.

## Features

- Natural language query understanding for retail analytics
- SQL generation using LangGraph workflow nodes
- Read-only MySQL query execution with safety validation
- Conversation memory persisted in SQLite via LangGraph checkpoints
- Session selection and history replay
- Graph architecture image export to `evidence/architecture_diagram.png`

## Repository Structure

- `src/`
  - `app.py` — CLI entry point and session interaction
  - `graph.py` — LangGraph workflow definition and graph image export
  - `memory.py` — SQLite-backed session memory manager
  - `sql_tools.py` — SQL execution and read-only safety wrapper
  - `tiger_gateway_client.py` — Tiger AI Gateway request helper
  - `safety.py` — SQL validation logic
  - `config.py` — environment configuration loader
- `database/`
  - `mysql_schema.sql` — database schema definition
  - `load_data.py` — data load script for MySQL
  - `schema_reference.md` — schema documentation used by the agent
- `tests/` — pytest unit tests
- `evidence/` — output artifacts, including generated graph images
- `outputs/` — SQLite checkpoint database storage

## Requirements

- Python 3.13
- MySQL server accessible from the machine
- A Tiger AI Gateway API key and endpoint

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root with the following variables:

```bash
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=retail_agent_assignment
MYSQL_USER=root
MYSQL_PASSWORD=

TIGER_AI_GATEWAY_URL=https://api.ai-gateway.tigeranalytics.com/v1/chat/completions
TIGER_AI_GATEWAY_API_KEY=YOUR_API_KEY
TIGER_AI_GATEWAY_MODEL=gpt-4o-mini
```

## Database Setup

Create the MySQL schema and load sample data:

```bash
mysql -u root -p < database/mysql_schema.sql
python database/load_data.py
```

Ensure the database name and credentials match the `.env` values.

## Running the Agent

Start the CLI agent from the project root:

```bash
source .venv/bin/activate
python src/app.py
```

Follow the prompts to select or create a session, then ask retail questions like:

- "Show top selling products by revenue."
- "How many returns did we get in July?"
- "What is the total sales for store ST-001?"

## Testing

Run the unit tests with:

```bash
source .venv/bin/activate
python -m pytest tests/ -v
```

## Notes

- The agent only allows safe, read-only `SELECT` queries.
- Conversation history is persisted in `outputs/checkpoints.sqlite`.
- The graph architecture is exported to `evidence/architecture_diagram.png` when the workflow is built.
- If you run `python src/app.py`, the application already injects the project root into `sys.path` so the package imports resolve correctly.
