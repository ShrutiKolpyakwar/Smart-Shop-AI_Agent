import sqlite3
DB_PATH = "data/shop.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def add_product(name, category, quantity, price, rack):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM products
        WHERE product_name = ?
    """, (name,))

    if cursor.fetchone() is None:
        cursor.execute("""
            INSERT INTO products
            (product_name, category, quantity, price, rack_location)
            VALUES (?, ?, ?, ?, ?)
        """, (name, category, quantity, price, rack))

    conn.commit()
    conn.close()

def update_product_name():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET product_name = 'Chain'
        WHERE product_name = 'Chail'
    """)

    conn.commit()
    conn.close()


def add_sample_products():

    products = [
        ("Chain", "General Store", 20, 10, "Rack 1"),
        ("Soap", "General Store", 15, 35, "Rack 2"),
        ("Necklace", "Jewellery", 5, 150, "Jewellery Rack"),
        ("Rings", "Jewellery", 10, 50, "Jewellery Rack"),
        ("Pen", "General Store", 50, 10, "Rack 1"),
        ("Notebook", "General Store", 30, 40, "Rack 2"),
        ("Shampoo", "General Store", 20, 80, "Rack 3"),
        ("Earrings", "Jewellery", 15, 120, "Jewellery Rack 1"),
        ("Bangles", "Jewellery", 25, 100, "Jewellery Rack 2"),
        ("Hair Clips", "Accessories", 20, 30, "Accessories Rack")
    ]

    for product in products:
        add_product(*product)

def clean_duplicate_products():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM products
        WHERE id NOT IN (
            SELECT MIN(id)
            FROM products
            GROUP BY product_name
        )
    """)

    conn.commit()
    conn.close()

def view_products():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT product_name, category, quantity, price, rack_location
        FROM products
        ORDER BY id
    """)

    products = cursor.fetchall()

    print("\n------ SHOP INVENTORY ------")

    for index, product in enumerate(products, start=1):
        print((index, *product))

    print("----------------------------")
    print(f"Total Products: {len(products)}")

    conn.close()

if __name__ == "__main__":
    update_product_name()
    add_sample_products()
    clean_duplicate_products()
    view_products()
