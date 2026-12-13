import sqlite3
def create_database():
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER DEFAULT 0,
            price REAL DEFAULT 0,
            rack_location TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL,
            sale_date DATE DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    conn.commit()
    conn.close()
    print("Database Created Successfully!")


def save_message(role, message):
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chat_messages (role, message)
        VALUES (?, ?)
    """, (role, message))

    conn.commit()
    conn.close()

def record_sale(product_id, quantity_sold):
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sales (product_id, quantity_sold)
        VALUES (?, ?)
    """, (product_id, quantity_sold))

    cursor.execute("""
        UPDATE products
        SET quantity = quantity - ?
        WHERE id = ? AND quantity >= ?
    """, (quantity_sold, product_id, quantity_sold))

    if cursor.rowcount == 0:
        conn.rollback()
        conn.close()
        return False

    conn.commit()
    conn.close()
    return True

def get_sales_data():
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            p.product_name,
            s.quantity_sold,
            s.sale_date
        FROM sales s
        JOIN products p ON s.product_id = p.id
        ORDER BY s.sale_date DESC
    """)

    sales = cursor.fetchall()
    conn.close()

    return sales

def get_chat_history():
    conn=sqlite3.connect('data/shop.db')
    cursor=conn.cursor()

    cursor.execute("""
    Select role,message,created_at 
    from chat_messages
    ORDER by id ASC
    """)

    messages = cursor.fetchall()
    conn.close()

    return messages


if __name__ == "__main__":
    create_database()
