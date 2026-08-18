import sqlite3
from langchain_core.tools import tool

# Helper function to connect to the database
def get_db_connection():
    conn = sqlite3.connect("inventory.db")
    conn.row_factory = sqlite3.Row  # Allows us to access columns by name
    return conn

@tool
def get_stock(item_name: str) -> str:
    """
    Checks the current inventory quantity and price for a specific item.
    Use this when a user asks how many of an item we have, or what it costs.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT quantity, price FROM inventory WHERE item_name LIKE ?", (f"%{item_name}%",))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return f"We have {result['quantity']} units of '{item_name}' in stock at ${result['price']} each."
    else:
        return f"Item '{item_name}' was not found in the inventory."

@tool
def update_stock(item_name: str, quantity_change: int) -> str:
    """
    Updates the inventory quantity for a specific item. 
    Use positive numbers to add stock, and negative numbers to remove stock.
    Use this when a user says we received new stock or sold some items.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # First, check if the item exists and get current quantity
    cursor.execute("SELECT quantity FROM inventory WHERE item_name LIKE ?", (f"%{item_name}%",))
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return f"Cannot update. Item '{item_name}' does not exist in the database."
    
    current_quantity = result['quantity']
    new_quantity = current_quantity + quantity_change
    
    # Prevent negative inventory
    if new_quantity < 0:
        conn.close()
        log_agent_decision(item_name, f"Change by {quantity_change}", "Escalate", f"Attempted negative inventory drop from {current_quantity}.")
        return f"Transaction failed: Cannot remove {abs(quantity_change)} items. We only have {current_quantity} in stock."
        
    elif quantity_change > 1000:
        conn.close()
        log_agent_decision(item_name, f"Change by {quantity_change}", "Quarantine", "Anomaly detected: Unrealistic stock increase.")
        return f"Transaction quarantined: Adding {quantity_change} items at once is highly anomalous and has been flagged for manual review."
    
    # Apply the update
    cursor.execute("UPDATE inventory SET quantity = ? WHERE item_name LIKE ?", (new_quantity, f"%{item_name}%"))
    conn.commit()
    conn.close()
    
    return f"Success! Inventory updated. We now have {new_quantity} units of '{item_name}'."

@tool
def check_low_stock() -> str:
    """
    Checks the database for any items that have fallen below their reorder threshold.
    Use this when a user asks what needs to be reordered or what is running low.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT item_name, quantity, reorder_threshold FROM inventory WHERE quantity <= reorder_threshold")
    results = cursor.fetchall()
    conn.close()
    
    if not results:
        return "All items are currently sufficiently stocked."
    
    low_stock_items = []
    for row in results:
        low_stock_items.append(f"- {row['item_name']}: {row['quantity']} left (Threshold: {row['reorder_threshold']})")
        
    formatted_list = "\n".join(low_stock_items)
    return f"The following items are running low and need to be reordered:\n{formatted_list}"

def log_agent_decision(item_name, proposed_change, decision, reasoning):
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO audit_logs (item_name, proposed_change, decision, reasoning)
        VALUES (?, ?, ?, ?)
    ''', (str(item_name), str(proposed_change), str(decision), str(reasoning)))
    conn.commit()
    conn.close()