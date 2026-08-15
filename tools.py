import sqlite3
from langchain_core.tools import tool

def get_db_connection():
    """Helper function to establish a database connection."""
    conn = sqlite3.connect("inventory.db")
    # This allows us to access columns by name (like a dictionary)
    conn.row_factory = sqlite3.Row 
    return conn

@tool
def check_stock(item_name: str) -> str:
    """Fetches the current stock quantity and price of a specific item in the inventory."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT quantity, price FROM inventory WHERE item_name = ?", (item_name,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return f"We have {result['quantity']} units of '{item_name}' in stock at ${result['price']} each."
    return f"Item '{item_name}' not found in the warehouse."

@tool
def check_low_stock(threshold: int = 10) -> str:
    """Returns a list of items that have a quantity below the given threshold. Useful for reordering."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT item_name, quantity FROM inventory WHERE quantity < ?", (threshold,))
    results = cursor.fetchall()
    conn.close()
    
    if results:
        items = [f"{row['item_name']} (Qty: {row['quantity']})" for row in results]
        return "Low stock items needing reorder: " + ", ".join(items)
    return "Inventory is healthy. No items are below the threshold."