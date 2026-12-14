import sqlite3
import chromadb
from google import genai
import os
from dotenv import load_dotenv
from database import get_sales_data

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# ---------------- PRODUCT DATA ----------------

def product_data():
    conn = sqlite3.connect("data/shop.db")

    products = conn.execute("""
        SELECT id, product_name, category, quantity, price, rack_location
        FROM products
    """).fetchall()

    conn.close()
    return products


def create_documents():
    products = product_data()
    documents = []

    for product in products:
        product_id, name, category, quantity, price, location = product

        text = f"""
        Product: {name}
        Category: {category}
        Quantity: {quantity}
        Price: Rs. {price}
        Location: {location}
        """

        documents.append(text)

    return documents


# ---------------- SALES DATA ----------------

def create_sales_documents():
    sales = get_sales_data()
    documents = []

    for product_name, quantity_sold, sale_date in sales:
        text = f"""
        Product: {product_name}
        Quantity Sold: {quantity_sold}
        Sale Date: {sale_date}
        """
        documents.append(text)

    return documents


# ---------------- CHROMADB STORAGE ----------------

def store_in_chroma():
    client = chromadb.PersistentClient(path="data/chroma_db")
    collection = client.get_or_create_collection(name="shop_products")

    documents = create_documents()

    collection.upsert(
        ids=[str(i) for i in range(len(documents))],
        documents=documents
    )

    print("Products stored in ChromaDB successfully!")


def store_sales_in_chroma():
    client = chromadb.PersistentClient(path="data/chroma_db")
    collection = client.get_or_create_collection(name="shop_sales")

    documents = create_sales_documents()

    if not documents:
        print("No sales records available yet.")
        return

    collection.upsert(
        ids=[f"sale_{i}" for i in range(len(documents))],
        documents=documents
    )

    print("Sales history stored in ChromaDB successfully!")


# ---------------- SEARCH PRODUCTS ----------------

def search_products(query):
    client = chromadb.PersistentClient(path="data/chroma_db")
    collection = client.get_or_create_collection(name="shop_products")

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=100
    )

    return results["documents"][0]


def search_sales(query):
    client = chromadb.PersistentClient(path="data/chroma_db")
    collection = client.get_or_create_collection(name="shop_sales")

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=3
    )

    return results["documents"][0]


# ---------------- SALES AI ----------------

def get_sales_answer(question):

    q = question.lower()
    conn = sqlite3.connect("data/shop.db")

    # BEST SELLING PRODUCT - CHECK FIRST

    if any(phrase in q for phrase in [
    "best", "most sold", "sold the most",
    "top selling", "best selling", "highest selling"
]):

        result = conn.execute("""
            SELECT p.product_name, SUM(s.quantity_sold)
            FROM sales s
            JOIN products p ON p.id = s.product_id
            GROUP BY p.id
            ORDER BY SUM(s.quantity_sold) DESC
            LIMIT 1
        """).fetchone()

        conn.close()

        if result:
            return f"🏆 Best Selling Product: {result[0]} ({result[1]} units sold)"

        return "No sales records available yet."

    # TOTAL TRANSACTIONS

    if "transaction" in q:

        result = conn.execute(
            "SELECT COUNT(*) FROM sales"
        ).fetchone()

        conn.close()
        return f"🧾 Total Sales Transactions: {result[0]}"

    # TOTAL PRODUCTS SOLD

        # TOTAL PRODUCTS SOLD

    if any(phrase in q for phrase in [
        "products sold",
        "product were sold",
        "products were sold",
        "how many products",
        "how many sold",
        "total sold",
        "quantity sold"
    ]):

        result = conn.execute(
            "SELECT SUM(quantity_sold) FROM sales"
        ).fetchone()

        conn.close()
        return f"📦 Total Products Sold: {result[0] or 0}"


# ---------------- MAIN RAG FUNCTION ----------------

def ask_rag(question):

    sales_answer = get_sales_answer(question)

    if sales_answer:
        return sales_answer

    # LOW STOCK

    if "low stock" in question.lower():

        conn = sqlite3.connect("data/shop.db")

        products = conn.execute("""
            SELECT product_name, quantity, rack_location
            FROM products
            WHERE quantity <= 5
        """).fetchall()

        conn.close()

        if not products:
            return "All products have sufficient stock!"

        answer = "⚠️ Low Stock Products (Quantity <= 5):\n"

        for name, quantity, location in products:
            answer += f"\n{name} - {quantity} units - {location}"

        return answer

    # PRODUCT RAG SEARCH

    relevant_products = search_products(question)

    if not relevant_products:
        return "No product information available."

    context = "\n".join(relevant_products)

    prompt = f"""
    You are Smart Shop AI.

    Answer using ONLY the inventory context.
    Never invent product details.

    Inventory Context:
    {context}

    User Question:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


# ---------------- TEST ----------------

if __name__ == "__main__":

    store_in_chroma()

    question = "Which product sold the most?"
    answer = ask_rag(question)

    print("\nSmart Shop AI Response:\n")
    print(answer)
