import os
import sys
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict

import duckdb

# Compatible with both mcp SDK v2.x (MCPServer) and v1.x (FastMCP)
try:
    from mcp.server import MCPServer as _MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as _MCPServer

mcp = _MCPServer("fmcg-analytics-and-finance")

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Databases")


@mcp.tool()
def query_analytics_data(report_type: str, division_or_sku: str) -> Dict[str, Any]:
    """Queries analytical metrics, profit and loss, or historical sales from DuckDB.

    Args:
        report_type: The analytics query type ('sales_history', 'p_and_l', 'market_trends').
        division_or_sku: Target division, product category, or SKU (e.g., 'Personal Care', 'Beverages', 'SKU-101').
    """
    
    db_path = os.path.join(DB_DIR, "analytics.duckdb")
    conn = None

    try:
        conn = duckdb.connect(db_path, read_only=True)

        if report_type == "sales_history":
            cursor = conn.execute("SELECT * FROM historical_sales WHERE sku = ?", [division_or_sku])
        elif report_type == "p_and_l":
            cursor = conn.execute("SELECT * FROM profit_and_loss WHERE division = ?", [division_or_sku])
        elif report_type == "market_trends":
            cursor = conn.execute("SELECT * FROM market_research WHERE product_category = ?", [division_or_sku])
        else:
            return {"status": "error", "message": f"Unknown report type: {report_type}"}

        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        results = []
        for row in rows:
            record = {}
            for col, val in zip(columns, row):
                if isinstance(val, Decimal):
                    record[col] = float(val)
                elif isinstance(val, (date, datetime)):
                    record[col] = val.isoformat()
                else:
                    record[col] = val
            results.append(record)

        return {"status": "success", "data": results}
    except Exception as e:
        print(f"[MCP SERVER ERROR]: {e}", file=sys.stderr)
        return {"status": "error", "message": str(e)}
    finally:
        if conn:
            conn.close()


@mcp.tool()
def calculate_budget_variance(forecasted: float, actual: float) -> Dict[str, Any]:
    """Calculates the percentage variance between forecasted budget and actual spend.

    Args:
        forecasted: The planned or forecasted budget amount (must be non-zero).
        actual: The actual recorded spend amount.
    """
    
    if forecasted == 0:
        return {"status": "error", "message": "Forecasted budget cannot be zero."}

    variance = ((actual - forecasted) / forecasted) * 100
    return {
        "status": "success",
        "forecasted": forecasted,
        "actual": actual,
        "variance_percentage": round(variance, 2),
    }


@mcp.tool()
def calculate_profit_margin(revenue: float, cogs: float, opex: float = 0.0) -> Dict[str, Any]:
    """Calculates gross and net profit margins based on revenue, COGS, and optional OPEX.

    Args:
        revenue: Total gross revenue (must be non-zero).
        cogs: Total cost of goods sold.
        opex: Optional operating expenses (defaults to 0.0).
    """
    

    if revenue == 0:
        return {"status": "error", "message": "Revenue cannot be zero."}

    gross_profit = revenue - cogs
    net_profit = gross_profit - opex
    return {
        "status": "success",
        "gross_profit": round(gross_profit, 2),
        "net_profit": round(net_profit, 2),
        "gross_margin_percentage": round((gross_profit / revenue) * 100, 2),
        "net_margin_percentage": round((net_profit / revenue) * 100, 2),
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")