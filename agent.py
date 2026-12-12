import os
import re
import sqlite3
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL = "gemini-3.8-flash"
DB_PATH = "data/shop.db"

class SmartShopAgent:

    def __init__(self):
        self.name = "Smart Shop AI Agent"

    # Get actual shop inventory
    def get_products(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT product_name, category, quantity,
                       price, rack_location
                FROM products
            """)
            products = cursor.fetchall()
            conn.close()
            return products

        except sqlite3.Error as e:
            print("Database error:", e)
            return []

    # Search product by name
    def search_product(self, query):

        products = self.get_products()
        query = query.lower().strip()

        for product in products:
            name = product[0].lower()

            if name in query:
                return self.generate_response(product)

        return None

    # Generate product response
    def generate_response(self, product):

        name, category, quantity, price, location = product

        if quantity <= 0:
            return {
                "found": True,
                "message": (
                    f"Sorry! {name} is currently out of stock. "
                    "I can notify the shop owner."
                ),
                "action": "notify_owner"
            }

        return {
            "found": True,
            "message": (
                f"Yes! {name} is available in our shop. 😊\n\n"
                f"📦 Category: {category}\n"
                f"💰 Price: ₹{price}\n"
                f"📍 Location: {location}\n"
                f"Stock available: {quantity} units."
            ),
            "action": "show_location"
        }

    # Gemini conversational intelligence
    def ask_gemini(self, query):

        if not client:
            return {
                "found": False,
                "message": (
                    "AI service is not configured. "
                    "Please check your GEMINI_API_KEY in the .env file."
                ),
                "action": "error"
            }

        products = self.get_products()

        catalog = "\n".join([
            f"Name: {p[0]}, Category: {p[1]}, "
            f"Stock: {p[2]}, Price: ₹{p[3]}, "
            f"Location: {p[4]}"
            for p in products
        ])

        prompt = f"""
You are Smart Shop AI, an intelligent and friendly shopping assistant.

Your job is to communicate naturally like a helpful human assistant.

SHOP INVENTORY:
{catalog}

CUSTOMER MESSAGE:
{query}

IMPORTANT INSTRUCTIONS:

1. Understand the customer's actual intention.
2. Handle greetings, casual conversations and general questions naturally.
3. If someone says Hi, Hello or How are you, respond politely.
4. Explain your capabilities when customers ask what you can do.
5. Help customers discover products and make shopping decisions.
6. Recommend relevant products from the available inventory.
7. If a customer asks for a specific product that is not listed,
   clearly say that it is not currently listed in our inventory.
8. Never invent product names, prices, stock quantities or rack locations.
9. For product questions, use only the inventory information above.
10. If the customer asks for recommendations, suggest suitable
    available products and explain why they may be relevant.
11. Understand English, Hindi and Marathi messages.
12. Reply in the same language used by the customer.
13. Keep replies friendly, natural and conversational.
14. Do not sound like a fixed rule-based chatbot.
15. Ask a relevant follow-up question when it helps the customer.

Remember:
You are Smart Shop AI, not a general search engine.
Be helpful, accurate and conversational.
"""
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt
            )

            answer = response.text

            if not answer:
                answer = "Sorry, I couldn't prepare an answer. Please try again."

            return {
                "found": True,
                "message": answer,
                "action": "ai_response"
            }

        except Exception as e:
            return {
                "found": False,
                "message": f"AI service error: {str(e)}",
                "action": "error"
            }

    # Main request processor
    def process_request(self, query):

        if not query or not query.strip():
            return {
                "found": False,
                "message": "Please enter your question.",
                "action": "none"
            }

        original_query = query.strip()
        query = original_query.lower()

        products = self.get_products()

        if not products:
            return {
                "found": False,
                "message": "Shop inventory is currently unavailable.",
                "action": "error"
            }

        # Low stock questions
        if any(word in query for word in [
            "low stock", "less stock", "stock alert",
            " कमी स्टॉक", "कम स्टॉक"
        ]):

            low_items = [p for p in products if p[2] <= 5]

            if low_items:
                details = ", ".join(
                    [f"{p[0]} ({p[2]} units)" for p in low_items]
                )
                message = f"These products have low stock: {details}."
            else:
                message = "All products have sufficient stock."

            return {
                "found": True,
                "message": message,
                "action": "show_stock"
            }

        # Price-based search
        price_match = re.search(
            r"(?:under|below|less than|cheaper than)"
            r"\s*(?:rs\.?|₹)?\s*(\d+)",
            query
        )

        if price_match:

            limit = float(price_match.group(1))
            filtered = [p for p in products if p[3] < limit]

            if filtered:
                details = "\n".join(
                    [f"• {p[0]} - ₹{p[3]}" for p in filtered]
                )
                message = f"Products below ₹{limit}:\n{details}"
            else:
                message = f"No products found below ₹{limit}."

            return {
                "found": True,
                "message": message,
                "action": "show_products"
            }

        # Category search
        category_keywords = {
            "jewellery": ["jewellery", "jewelry"],
            "general store": ["general store", "grocery"],
            "accessories": ["accessories", "accessory"]
        }

        for category, keywords in category_keywords.items():

            if any(word in query for word in keywords):

                matching = [
                    p for p in products
                    if p[1].lower() == category
                ]

                if matching:
                    details = "\n".join([
                        f"• {p[0]} - ₹{p[3]} "
                        f"({p[2]} available)"
                        for p in matching
                    ])

                    return {
                        "found": True,
                        "message": (
                            f"Here are our {category} products:\n\n"
                            f"{details}"
                        ),
                        "action": "show_products"
                    }

        # Direct product search
        result = self.search_product(query)

        if result:
            return result

        # All other questions go to Gemini
        return self.ask_gemini(original_query)


agent = SmartShopAgent()
