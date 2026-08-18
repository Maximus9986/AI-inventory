import sqlite3

def init_db():
    # 1. Connect to the database (this creates the file if it doesn't exist)
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    # 2. Create the inventory table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            reorder_threshold INTEGER NOT NULL DEFAULT 10
        )
    """)
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            item_name TEXT,
            proposed_change TEXT,
            decision TEXT,
            reasoning TEXT
        )
    ''')

    # 3. Seed the warehouse with mock data
    sample_items = [
        ("Ergonomic Office Chair", "Furniture", 15, 199.99, 10),
        ("27-inch 4K Monitor", "Electronics", 8, 349.50, 5),
        ("Mechanical Keyboard", "Electronics", 25, 89.99, 15),
        ("Wireless Mouse", "Electronics", 4, 29.99, 10),  # Low stock
        ("Standing Desk", "Furniture", 2, 450.00, 5),    # Low stock
        ("USB-C Hub", "Accessories", 40, 15.00, 20)
    ]

    # Insert items, ignoring if they already exist
    cursor.executemany("""
        INSERT OR IGNORE INTO inventory (item_name, category, quantity, price, reorder_threshold)
        VALUES (?, ?, ?, ?, ?)
    """, sample_items)

    # 4. Save changes and close connection
    conn.commit()
    conn.close()
    
    print("✅ Database successfully created and seeded with mock inventory!")

if __name__ == "__main__":
    init_db()