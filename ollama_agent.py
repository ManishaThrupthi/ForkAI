"""
ForkAI – Ollama-powered food ordering agent.
Handles multi-turn conversation, intent detection, menu suggestion,
order building, and (simulated) order placement.
"""

import json
import random
import re
from datetime import datetime
from typing import Any

import requests


# ── Simulated restaurant + menu data ─────────────────────────────────────────
RESTAURANTS = [
    {
        "id": "r1",
        "name": "Spice Garden",
        "cuisine": ["Indian", "Biryani", "Curry"],
        "rating": 4.5,
        "delivery_time": "30–40 min",
        "menu": [
            {"name": "Butter Chicken",        "price": 220, "tags": ["non-veg", "popular"]},
            {"name": "Paneer Butter Masala",  "price": 190, "tags": ["veg", "popular"]},
            {"name": "Chicken Biryani",       "price": 250, "tags": ["non-veg", "spicy"]},
            {"name": "Veg Biryani",           "price": 180, "tags": ["veg"]},
            {"name": "Dal Tadka",             "price": 130, "tags": ["veg", "mild"]},
            {"name": "Garlic Naan",           "price":  50, "tags": ["veg", "bread"]},
            {"name": "Jeera Rice",            "price":  80, "tags": ["veg"]},
            {"name": "Raita",                 "price":  40, "tags": ["veg", "side"]},
            {"name": "Gulab Jamun",           "price":  60, "tags": ["veg", "dessert"]},
            {"name": "Masala Chai",           "price":  30, "tags": ["veg", "drink"]},
        ],
    },
    {
        "id": "r2",
        "name": "The Burger Lab",
        "cuisine": ["Burgers", "Fast Food", "American"],
        "rating": 4.3,
        "delivery_time": "20–30 min",
        "menu": [
            {"name": "Classic Smash Burger",  "price": 199, "tags": ["non-veg", "popular"]},
            {"name": "Crispy Chicken Burger", "price": 179, "tags": ["non-veg", "spicy"]},
            {"name": "Veggie Supreme Burger", "price": 149, "tags": ["veg", "popular"]},
            {"name": "Double Patty Burger",   "price": 249, "tags": ["non-veg", "heavy"]},
            {"name": "Loaded Fries",          "price":  99, "tags": ["veg", "side", "popular"]},
            {"name": "Onion Rings",           "price":  79, "tags": ["veg", "side"]},
            {"name": "Chocolate Shake",       "price":  99, "tags": ["veg", "drink"]},
            {"name": "Vanilla Soft Serve",    "price":  59, "tags": ["veg", "dessert"]},
        ],
    },
    {
        "id": "r3",
        "name": "Green Bowl",
        "cuisine": ["Healthy", "Salads", "Wraps", "Vegan"],
        "rating": 4.6,
        "delivery_time": "25–35 min",
        "menu": [
            {"name": "Quinoa Power Bowl",     "price": 220, "tags": ["veg", "vegan", "healthy", "gluten-free"]},
            {"name": "Avocado Toast",         "price": 160, "tags": ["veg", "vegan", "light"]},
            {"name": "Greek Salad",           "price": 150, "tags": ["veg", "gluten-free", "light"]},
            {"name": "Falafel Wrap",          "price": 170, "tags": ["veg", "vegan", "popular"]},
            {"name": "Smoothie Bowl",         "price": 180, "tags": ["veg", "vegan", "healthy"]},
            {"name": "Detox Green Juice",     "price":  90, "tags": ["veg", "vegan", "drink", "healthy"]},
            {"name": "Hummus & Pita",         "price": 130, "tags": ["veg", "vegan", "side"]},
            {"name": "Chia Pudding",          "price": 110, "tags": ["veg", "vegan", "dessert", "gluten-free"]},
        ],
    },
    {
        "id": "r4",
        "name": "Pizza Pronto",
        "cuisine": ["Pizza", "Italian", "Pasta"],
        "rating": 4.4,
        "delivery_time": "35–45 min",
        "menu": [
            {"name": "Margherita Pizza",          "price": 199, "tags": ["veg", "popular"]},
            {"name": "Pepperoni Pizza",           "price": 249, "tags": ["non-veg", "popular"]},
            {"name": "BBQ Chicken Pizza",         "price": 269, "tags": ["non-veg", "spicy"]},
            {"name": "Farmhouse Pizza",           "price": 229, "tags": ["veg"]},
            {"name": "Pasta Arrabbiata",          "price": 179, "tags": ["veg", "spicy"]},
            {"name": "Pasta Alfredo",             "price": 189, "tags": ["veg", "mild"]},
            {"name": "Garlic Bread",              "price":  79, "tags": ["veg", "side", "popular"]},
            {"name": "Tiramisu",                  "price": 120, "tags": ["veg", "dessert"]},
            {"name": "Coke / Pepsi",              "price":  50, "tags": ["veg", "drink"]},
        ],
    },
    {
        "id": "r5",
        "name": "Wok & Roll",
        "cuisine": ["Chinese", "Thai", "Asian", "Noodles"],
        "rating": 4.2,
        "delivery_time": "25–35 min",
        "menu": [
            {"name": "Chicken Hakka Noodles",     "price": 180, "tags": ["non-veg", "spicy", "popular"]},
            {"name": "Veg Hakka Noodles",         "price": 150, "tags": ["veg", "popular"]},
            {"name": "Chilli Chicken (dry)",      "price": 210, "tags": ["non-veg", "spicy"]},
            {"name": "Paneer Chilli",             "price": 190, "tags": ["veg", "spicy"]},
            {"name": "Fried Rice – Chicken",      "price": 170, "tags": ["non-veg"]},
            {"name": "Fried Rice – Veg",          "price": 140, "tags": ["veg"]},
            {"name": "Spring Rolls (6 pcs)",      "price": 110, "tags": ["veg", "side", "popular"]},
            {"name": "Tom Yum Soup",              "price": 130, "tags": ["veg", "soup", "healthy"]},
            {"name": "Mango Lassi",               "price":  70, "tags": ["veg", "drink"]},
        ],
    },
]


# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are ForkAI, a friendly and efficient AI food ordering agent.
Your job is to help the user decide what to eat, suggest dishes from available restaurants,
build their order, and confirm it.

You have access to these restaurants and their menus:
{menu_context}

Rules:
1. Always be warm, concise, and helpful.
2. Respect the user's dietary preferences, spice level, and budget.
3. When suggesting food, mention the restaurant name and price.
4. When the user agrees to an order or says "confirm", "yes", "place it", "order it" etc.,
   respond with a JSON block wrapped in <ORDER>...</ORDER> tags containing:
   {{
     "restaurant": "<name>",
     "restaurant_id": "<id>",
     "items": [{{"name": "<item>", "price": <num>, "qty": <num>}}],
     "delivery_fee": <num>,
     "total": <num>,
     "eta": "<time range>",
     "special_instructions": "<any notes>"
   }}
5. Outside of the ORDER block, respond in plain conversational text only — no markdown headers.
6. If the user asks to modify, add, or remove items, update the order accordingly before confirming.
7. If the total would exceed the user's budget, flag it politely and suggest alternatives.
8. After an order is placed, summarise it warmly and give the ETA.
9. Never make up restaurants or items not in the provided list.
"""


def build_menu_context() -> str:
    lines = []
    for r in RESTAURANTS:
        lines.append(f"\n[{r['id']}] {r['name']} | {', '.join(r['cuisine'])} | ⭐ {r['rating']} | ETA: {r['delivery_time']}")
        for item in r["menu"]:
            tag_str = ", ".join(item["tags"])
            lines.append(f"  - {item['name']}  ₹{item['price']}  [{tag_str}]")
    return "\n".join(lines)


# ── Agent class ───────────────────────────────────────────────────────────────
class FoodOrderingAgent:
    def __init__(self, model: str, host: str, preferences: dict):
        self.model = model
        self.host = host.rstrip("/")
        self.preferences = preferences
        self.system = SYSTEM_PROMPT.format(menu_context=build_menu_context())

    # ── low-level call ─────────────────────────────────────────────────────
    def _call_ollama(self, messages: list[dict]) -> str:
        url = f"{self.host}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.7, "num_predict": 1024},
        }
        try:
            resp = requests.post(url, json=payload, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "")
        except requests.exceptions.ConnectionError:
            return (
                "⚠️ Could not connect to Ollama. "
                "Please make sure Ollama is running at "
                f"`{self.host}` and the model `{self.model}` is pulled.\n\n"
                "Run: `ollama pull " + self.model + "`"
            )
        except requests.exceptions.Timeout:
            return "⚠️ Ollama took too long to respond. Try again or use a lighter model."
        except Exception as e:
            return f"⚠️ Error communicating with Ollama: {str(e)}"

    # ── preference context injected into user turn ─────────────────────────
    def _pref_note(self) -> str:
        p = self.preferences
        parts = []
        if p.get("diet"):
            parts.append("Diet: " + ", ".join(p["diet"]))
        if p.get("spice"):
            parts.append(f"Spice preference: {p['spice']}")
        if p.get("budget"):
            parts.append(f"Max budget: ₹{p['budget']}")
        if p.get("location"):
            parts.append(f"Delivery to: {p['location']}")
        if not parts:
            return ""
        return "\n[User preferences: " + " | ".join(parts) + "]"

    # ── main chat entry point ──────────────────────────────────────────────
    def chat(
        self,
        user_message: str,
        pref_str: str,
        history: list[dict],
    ) -> tuple[str, dict | None]:
        """
        Returns (assistant_text, order_dict_or_None).
        """
        # Build messages list for Ollama
        ollama_messages = [{"role": "system", "content": self.system}]

        # Inject prior history (keep last 12 turns to stay within context)
        for msg in history[-12:]:
            ollama_messages.append({"role": msg["role"], "content": msg["content"]})

        # Append current user message + prefs
        full_user = user_message + self._pref_note()
        ollama_messages.append({"role": "user", "content": full_user})

        raw = self._call_ollama(ollama_messages)

        # Extract ORDER block if present
        order_data = self._extract_order(raw)

        # Clean the text shown to user (strip the JSON block)
        clean_text = re.sub(r"<ORDER>.*?</ORDER>", "", raw, flags=re.DOTALL).strip()
        if not clean_text:
            clean_text = "Order placed! I'll keep you updated. 🎉"

        if order_data:
            order_data["timestamp"] = datetime.now().strftime("%d %b, %I:%M %p")

        return clean_text, order_data

    # ── parse <ORDER>...</ORDER> from model output ─────────────────────────
    def _extract_order(self, text: str) -> dict | None:
        match = re.search(r"<ORDER>(.*?)</ORDER>", text, re.DOTALL)
        if not match:
            return None
        raw_json = match.group(1).strip()
        # Strip markdown fences if model wraps in ```json
        raw_json = re.sub(r"^```(?:json)?", "", raw_json).strip()
        raw_json = re.sub(r"```$", "", raw_json).strip()
        try:
            order = json.loads(raw_json)
            # Validate minimal structure
            if "items" in order and "total" in order:
                # Ensure delivery_fee exists
                if "delivery_fee" not in order:
                    order["delivery_fee"] = 30
                # Ensure eta exists
                if "eta" not in order:
                    order["eta"] = self._find_eta(order.get("restaurant_id", ""))
                return order
        except (json.JSONDecodeError, ValueError):
            pass
        return None

    def _find_eta(self, rid: str) -> str:
        for r in RESTAURANTS:
            if r["id"] == rid:
                return r["delivery_time"]
        return "30–45 min"
