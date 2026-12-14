import sqlite3
import hashlib
import os
def hash_password(password):
    salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        100000
    )

    return password_hash.hex(), salt.hex()

def register_user(username, email, password):
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    password_hash, salt = hash_password(password)

    try:
        cursor.execute("""
    INSERT INTO users
    (username, email, password, password_hash, salt)
    VALUES (?, ?, ?, ?, ?)
""", (username, email, "", password_hash, salt))

        conn.commit()
        return True, "Registration successful!"

    except sqlite3.IntegrityError:
        return False, "Username or Email already exists!"

    finally:
        conn.close()


def login_user(email, password):
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, password_hash, salt
        FROM users
        WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return None

    user_id, stored_hash, salt = user

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        100000
    ).hex()

    if password_hash == stored_hash:
        return user_id

    return None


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
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
    """)
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]

    if "email" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")

    if "password_hash" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")

    if "salt" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN salt TEXT")

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email
        ON users(email)
    """)
    conn.commit()
    conn.close()
    print("Database Created Successfully!")


def save_message(user_id, role, message):
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO chat_messages (user_id, role, message)
        VALUES (?, ?, ?)
    """, (user_id, role, message))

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

def get_chat_history(user_id):
    conn = sqlite3.connect("data/shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, message, created_at
        FROM chat_messages
        WHERE user_id = ?
        ORDER BY id ASC
    """, (user_id,))

    history = cursor.fetchall()
    conn.close()

    return history

    return messages


if __name__ == "__main__":
    create_database()
