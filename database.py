from streamlit import cursor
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
