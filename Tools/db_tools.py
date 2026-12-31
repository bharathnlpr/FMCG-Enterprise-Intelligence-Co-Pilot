import sqlite3
import json
import os
from typing import Dict, Any
from google.adk.tools import ToolContext

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Databases")



def set_employee_session(employee_id: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Verifies an employee_id in operational.db and stores their clearance_level in session state.

    Args:
        employee_id: Employee ID string (e.g., 'EMP-102').
    """
    emp_id = employee_id.strip().upper()
    db_path = os.path.join(DB_DIR, "operational.db")
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            "SELECT employee_id, employee_name, clearance_level FROM employees WHERE UPPER(employee_id) = ?",
            (emp_id,),
        ).fetchone()
        if not row:
            return {
                "status": "Unauthorized",
                "message": f"Employee ID '{emp_id}' not found in HR records.",
            }

        tool_context.state["employee_id"] = row[0]
        tool_context.state["clearance_level"] = int(row[2])
        return {
            "status": "Authorized",
            "employee_id": row[0],
            "name": row[1],
            "clearance_level": int(row[2]),
        }
    finally:
        conn.close()

def query_operational_data(entity: str, identifier: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Queries operational data like inventory, items, suppliers, or employees from SQLite.

    Args:
        entity: The target domain ('inventory', 'item', 'supplier', 'employee').
        identifier: The specific ID or SKU to filter by (e.g., 'SKU-101', 'SUP-01', 'EMP-101').
    """
    user_clearance = tool_context.state.get("clearance_level")
    if user_clearance is None:
        return {
            "status": "Unauthorized",
            "message": "Session not authorized. Provide a valid employee_id first.",
    }
    print(f"\n[SYSTEM LOG] Executing query_operational_data | Entity: {entity} | ID: {identifier} | Clearance: {user_clearance}")

    if entity == "employee" and user_clearance < 3:
        msg = "Unauthorized: Accessing employee records requires Clearance Level 3+."
        print(f"[SYSTEM LOG] RBAC BLOCKED: {msg}")
        return {"status": "error", "message": msg}

    db_path = os.path.join(DB_DIR, "operational.db")
    conn = None

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        if entity == "inventory":
            cursor.execute("SELECT * FROM inventory_logistics WHERE sku = ?", (identifier,))
        elif entity == "item":
            cursor.execute("SELECT * FROM item_catalog WHERE sku = ?", (identifier,))
        elif entity == "supplier":
            cursor.execute("SELECT * FROM suppliers WHERE supplier_id = ?", (identifier,))
        elif entity == "employee":
            cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (identifier,))
        else:
            msg = f"Unknown operational entity: {entity}"
            print(f"[TOOL ERROR]: {msg}")
            return {"status": "error", "message": msg}

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]
        results = [dict(zip(columns, row)) for row in rows]

        print(f"[SYSTEM LOG] Returned {len(results)} row(s): {results}")
        return {"status": "success", "data": results}
    except Exception as e:
        print(f"[TOOL ERROR]: {e}")
        return {"status": "error", "message": str(e)}
    finally:
        if conn:
            conn.close()

def retrieve_policy_documents(keyword: str, tool_context: ToolContext) -> Dict[str, Any]:
    """Searches corporate policies and product compliance regulations.

    Args:
        keyword: The search term to match policy titles or content (e.g., 'ESG', 'SLA', 'cold chain', 'dairy').
    """
    user_clearance = tool_context.state.get("clearance_level", 1)
    print(f"\n[SYSTEM LOG] Executing retrieve_policy_documents | Keyword: {keyword} | Clearance: {user_clearance}")

    file_path = os.path.join(DB_DIR, "policy_vector_db.json")

    try:
        if not os.path.exists(file_path):
            msg = "Policy document store not found."
            print(f"[TOOL ERROR]: {msg}")
            return {"status": "error", "message": msg}

        with open(file_path, "r", encoding="utf-8") as f:
            policies = json.load(f)

        normalized_tokens = keyword.lower().replace("-", " ").split()
        if not normalized_tokens:
            return {"status": "success", "matches_found": 0, "documents": []}

        matched_docs = []
        blocked_levels = []

        for policy in policies:
            searchable_text = f"{policy['title']} {policy['content']}".lower().replace("-", " ")
            if not all(token in searchable_text for token in normalized_tokens):
                continue

            req_level = policy.get("clearance_level_required", 1)
            if user_clearance < req_level:
                blocked_levels.append(req_level)
                continue

            matched_docs.append({
                "doc_id": policy["doc_id"],
                "title": policy["title"],
                "content": policy["content"]
            })

        if not matched_docs and blocked_levels:
            min_required = min(blocked_levels)
            msg = f"Unauthorized: Matching policy document(s) require Clearance Level {min_required}+ (current level: {user_clearance})."
            print(f"[SYSTEM LOG] RBAC BLOCKED: {msg}")
            return {"status": "error", "message": msg}

        print(f"[SYSTEM LOG] Policy matches found: {len(matched_docs)}")
        return {"status": "success", "matches_found": len(matched_docs), "documents": matched_docs}
    except Exception as e:
        print(f"[TOOL ERROR]: {e}")
        return {"status": "error", "message": str(e)}

