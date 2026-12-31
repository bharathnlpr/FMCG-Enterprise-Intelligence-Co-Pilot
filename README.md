# 🏭 FMCG Enterprise Intelligence Co-Pilot

An autonomous, multi-agent AI system built with **Google ADK**, **Model Context Protocol (MCP)**, and **DeepEval** to handle FMCG operational lookups, financial analytics, policy retrieval, and external market intelligence with session-based Role-Based Access Control (RBAC).

![Project Architecture](Arch%20Diagram.png)

## ✨ Key Features

- **Multi-Agent Orchestration (Google ADK):** A central `planner_agent` coordinates specialized sub-agents for database lookups, financial calculations, policy search, live web search, and response QA.
- **Hybrid MCP + Local Tool Architecture:** Stateless analytics and deterministic financial calculation tools run on a `stdio` MCP server (`MCP/fmcg_mcp_server.py`) connected via ADK `McpToolset` with per-agent `tool_filter` isolation, while RBAC-protected tools execute locally with ADK `ToolContext`.
- **Session-Based RBAC:** Verifies `employee_id` against `Databases/operational.db` via `set_employee_session` and enforces clearance levels through `ToolContext.state` before returning restricted HR, operational, or policy records.
- **Automated Quality Evaluation:** `eval_agent` scores responses for factual faithfulness and calculation accuracy using **DeepEval (`GEval`)** before returning the final output.

## 🧩 System Architecture

| Component | Role | Tools / Data Sources |
| :--- | :--- | :--- |
| `planner_agent` | Root orchestrator & session authorization | `set_employee_session` + sub-agent routing |
| `database_agent` | Operational & analytical data retrieval | Local SQLite (`operational.db`) + MCP DuckDB (`query_analytics_data`) |
| `financial_agent` | Deterministic financial math | MCP Financial Tools (`calculate_budget_variance`, `calculate_profit_margin`) |
| `document_agent` | Internal policy retrieval | Local Policy Vector DB (`policy_vector_db.json`) |
| `external_agent` | Live market & competitor intelligence | Google Search |
| `eval_agent` | Output verification & hallucination check | DeepEval (`GEval`) |

## 📁 Project Structure

```text
The FMCG Enterprise Intelligence Co-Pilot/
├── Agents/
│   ├── planner/
│   │   ├── __init__.py
│   │   └── agent.py
│   ├── __init__.py
│   ├── database_agent.py
│   ├── document_agent.py
│   ├── eval_agent.py
│   ├── external_agent.py
│   └── financial_agent.py
├── Databases/
│   └── setup_mock_dbs.py
├── MCP/
│   └── fmcg_mcp_server.py
├── Tools/
│   ├── db_tools.py
│   └── eval_tools.py
├── Arch Diagram.png
├── config.py
├── main.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## 🚀 Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/bharathnlpr/FMCG-Enterprise-Intelligence-Co-Pilot.git
   cd FMCG-Enterprise-Intelligence-Co-Pilot
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Add your `GOOGLE_API_KEY` inside `.env`.

5. **Generate mock databases**
   ```bash
   python Databases/setup_mock_dbs.py
   ```
   Creates `operational.db` (SQLite), `analytics.duckdb` (DuckDB), and `policy_vector_db.json`.

## 💻 Usage

**CLI (Multi-turn terminal mode):**
```bash
python main.py
```

**ADK Web UI (Trace & event inspector):**
```bash
adk web Agents
```

**Example Query:**
> *"EMP-102: Calculate the 2026-Q2 budget variance for Personal Care."*

## 🔒 Security Note

Currently, employee clearance is resolved via `set_employee_session(employee_id)` against `operational.db` for local CLI and `adk web` testing. For production deployments, this authorization step should be replaced by server-side SSO/JWT authentication middleware that injects verified `employee_id` and `clearance_level` claims into ADK session state prior to agent execution.
