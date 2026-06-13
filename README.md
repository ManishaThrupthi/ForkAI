# 🍽️ ForkAI – AI Food Ordering Agent

A fully local AI food ordering agent powered by **Ollama** and **Streamlit**.
No data leaves your machine.

---

## 📁 Project Structure

```
food_agent/
├── app.py             # Streamlit UI
├── ollama_agent.py    # Ollama agent + restaurant/menu data
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Install Ollama
Download from https://ollama.com and install for your OS.

### 2. Pull a model
```bash
ollama pull llama3.2
```
Other supported models: `llama3.1`, `mistral`, `gemma2`, `phi3`, `qwen2.5`

### 3. Start Ollama server
```bash
ollama serve
# Runs on http://localhost:11434 by default
```

### 4. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the app
```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## 🤖 Features

| Feature | Details |
|---|---|
| **Multi-turn chat** | Full conversation memory within a session |
| **5 restaurants** | Indian, Burgers, Healthy, Pizza, Asian |
| **Preference filters** | Diet type, spice level, budget, location |
| **Smart suggestions** | Agent respects your preferences when recommending |
| **Order builder** | Agent builds a structured order before confirming |
| **Order history** | Last 5 orders shown in the sidebar panel |
| **Stats dashboard** | Orders placed, total spent, exchanges count |
| **Quick prompts** | One-click suggestion pills for faster ordering |
| **Local & private** | 100% runs on your machine via Ollama |

---

## 💬 Example Conversations

```
You: "I want something spicy and vegetarian under ₹300 for lunch"
ForkAI: "I'd suggest the Paneer Chilli (₹190) from Wok & Roll with
         Veg Hakka Noodles (₹150)..."

You: "Sounds good, add a mango lassi and confirm"
ForkAI: "Perfect! Here's your order: [builds and confirms order]"
```

---

## 🔧 Configuration (Sidebar)

- **Ollama Model** – choose which local model to use
- **Ollama Host** – defaults to `http://localhost:11434`
- **Diet type** – Vegetarian, Vegan, Gluten-Free, Keto, Halal, Jain, Non-Veg
- **Spice level** – Mild → Extra Hot
- **Budget** – slider ₹100–₹2000
- **Delivery location** – free text

---

## 🛠 Adding More Restaurants / Menu Items

Edit the `RESTAURANTS` list in `ollama_agent.py`. Each item supports:
```python
{
    "name": "Dish Name",
    "price": 199,          # in ₹
    "tags": ["veg", "spicy", "popular", "gluten-free", ...]
}
```

---

## 📝 Notes

- The restaurant/menu data is **simulated** for demo purposes.
- To connect to a real food delivery API (Zomato, Swiggy, etc.),
  replace the `RESTAURANTS` data with live API calls in `ollama_agent.py`.
- Order placement is also simulated — extend `FoodOrderingAgent.chat()`
  to call a real ordering API when `order_data` is returned.
