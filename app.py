import streamlit as st
import json
import random
from datetime import datetime, timedelta
from ollama_agent import FoodOrderingAgent

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ForkAI – Food Ordering Agent",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Inter:wght@300;400;500;600&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0F0E0D;
    --surface:   #1A1916;
    --border:    #2E2C29;
    --accent:    #E8682A;
    --accent2:   #F0A500;
    --text:      #F2EDE8;
    --muted:     #8A8580;
    --success:   #4CAF7D;
    --danger:    #E85A4F;
}

/* ── Global reset ── */
html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

/* ── Headings ── */
h1, h2, h3 { font-family: 'DM Serif Display', serif !important; }

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #1A1916 0%, #2A1F14 60%, #1A1311 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 36px 40px 28px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(232,104,42,0.18) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.6rem;
    color: var(--text);
    margin: 0 0 6px;
    line-height: 1.1;
}
.hero-sub {
    font-size: 1rem;
    color: var(--muted);
    margin: 0;
}
.hero-badge {
    display: inline-block;
    background: rgba(232,104,42,0.15);
    border: 1px solid rgba(232,104,42,0.4);
    color: var(--accent);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 3px 10px;
    border-radius: 20px;
    margin-bottom: 12px;
}

/* ── Preference pills ── */
.pill-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0 14px; }
.pill {
    background: rgba(240,165,0,0.10);
    border: 1px solid rgba(240,165,0,0.35);
    color: var(--accent2);
    font-size: 0.78rem;
    font-weight: 500;
    padding: 4px 12px;
    border-radius: 20px;
    cursor: pointer;
    transition: background 0.2s;
}
.pill:hover { background: rgba(240,165,0,0.22); }

/* ── Chat bubbles ── */
.chat-wrap { display: flex; flex-direction: column; gap: 14px; padding: 4px 0; }

.bubble-user {
    display: flex; justify-content: flex-end;
}
.bubble-user .btext {
    background: var(--accent);
    color: #fff;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 16px;
    max-width: 85%;
    font-size: 0.93rem;
    line-height: 1.5;
}

.bubble-agent {
    display: flex; justify-content: flex-start; gap: 10px; align-items: flex-start;
}
.agent-avatar {
    width: 34px; height: 34px; min-width: 34px;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
}
.bubble-agent .btext {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px 18px 18px 18px;
    padding: 12px 16px;
    max-width: 90%;
    font-size: 0.93rem;
    line-height: 1.6;
}

/* ── Order card ── */
.order-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    margin-top: 10px;
}
.order-card h4 {
    font-family: 'DM Serif Display', serif;
    font-size: 1.1rem;
    margin: 0 0 12px;
    color: var(--accent2);
}
.order-row {
    display: flex; justify-content: space-between;
    border-bottom: 1px solid var(--border);
    padding: 6px 0;
    font-size: 0.88rem;
}
.order-row:last-of-type { border-bottom: none; }
.order-total {
    display: flex; justify-content: space-between;
    padding: 10px 0 0;
    font-weight: 600;
    font-size: 0.95rem;
    color: var(--accent);
}
.status-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(76,175,125,0.12);
    border: 1px solid rgba(76,175,125,0.3);
    color: var(--success);
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 20px;
    margin-top: 10px;
}

/* ── Input area ── */
.stTextInput > div > div > input {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-size: 0.95rem !important;
    padding: 12px 16px !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(232,104,42,0.2) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 10px 22px !important;
    transition: opacity 0.2s, transform 0.1s !important;
}
.stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
}

/* ── Selectbox / multiselect ── */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}

/* ── Section label ── */
.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 8px;
}

/* ── Metric cards ── */
.metric-row { display: flex; gap: 12px; margin-bottom: 20px; }
.metric-card {
    flex: 1;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 16px;
    text-align: center;
}
.metric-val {
    font-family: 'DM Serif Display', serif;
    font-size: 1.6rem;
    color: var(--accent);
    display: block;
}
.metric-lbl { font-size: 0.75rem; color: var(--muted); }

/* ── Scrollable chat container ── */
.chat-scroll {
    max-height: 720px;
    overflow-y: auto;
    padding-right: 4px;
}

/* ── Wider main container ── */
.block-container {
    max-width: 1400px !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}
.chat-scroll::-webkit-scrollbar { width: 4px; }
.chat-scroll::-webkit-scrollbar-thumb {
    background: var(--border);
    border-radius: 4px;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 18px 0 !important; }

/* ── Streamlit misc ── */
.stSpinner > div { border-top-color: var(--accent) !important; }
div[data-testid="stMarkdownContainer"] p { color: var(--text) !important; }
label, .stRadio label { color: var(--text) !important; }
</style>
""", unsafe_allow_html=True)


# ── Session state ────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "messages": [],
        "order_history": [],
        "current_order": None,
        "agent": None,
        "total_spent": 0.0,
        "orders_placed": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="hero-badge">⚙ Configuration</div>', unsafe_allow_html=True)
    st.markdown("### 🍽️ ForkAI Setup")
    st.markdown("---")

    ollama_model = st.selectbox(
        "Ollama Model",
        ["llama3.2", "llama3.1", "llama3", "mistral", "gemma2", "phi3", "qwen2.5"],
        index=0,
        help="Choose the local Ollama model to power the agent",
    )

    ollama_host = st.text_input(
        "Ollama Host URL",
        value="http://localhost:11434",
        help="Your local Ollama server URL",
    )

    st.markdown("---")
    st.markdown('<div class="section-label">Dietary Preferences</div>', unsafe_allow_html=True)

    diet = st.multiselect(
        "Diet type",
        ["Vegetarian", "Vegan", "Gluten-Free", "Keto", "Halal", "Jain", "Non-Veg"],
        default=[],
    )

    spice = st.select_slider(
        "Spice level",
        options=["Mild", "Medium", "Hot", "Extra Hot"],
        value="Medium",
    )

    budget = st.slider("Max budget per order (₹)", 100, 2000, 500, 50)

    st.markdown("---")
    st.markdown('<div class="section-label">Location</div>', unsafe_allow_html=True)
    location = st.text_input("Deliver to", value="Khopoli, Maharashtra")

    st.markdown("---")

    if st.button("🔄 New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.current_order = None
        st.session_state.agent = None
        st.rerun()

    if st.button("🗑️ Clear All History", use_container_width=True):
        for k in ["messages", "order_history", "current_order", "agent",
                  "total_spent", "orders_placed"]:
            st.session_state[k] = [] if k in ("messages", "order_history") else \
                                   None if k in ("current_order", "agent") else 0.0 if k == "total_spent" else 0
        st.rerun()

    st.markdown("---")
    st.markdown(
        '<p style="font-size:0.75rem;color:#8A8580;text-align:center;">'
        'Powered by Ollama · Runs 100% locally<br>No data leaves your machine</p>',
        unsafe_allow_html=True,
    )


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-badge">🤖 AI Food Agent · A Customised LLM</div>
  <div class="hero-title">ForkAI</div>
  <p class="hero-sub">Tell me what you're craving — I'll handle the rest.</p>
</div>
""", unsafe_allow_html=True)


# ── Stats row ────────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""
    <div class="metric-card">
      <span class="metric-val">{st.session_state.orders_placed}</span>
      <span class="metric-lbl">Orders Placed</span>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="metric-card">
      <span class="metric-val">₹{st.session_state.total_spent:.0f}</span>
      <span class="metric-lbl">Total Spent</span>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="metric-card">
      <span class="metric-val">{len(st.session_state.messages)//2}</span>
      <span class="metric-lbl">Exchanges</span>
    </div>""", unsafe_allow_html=True)


# ── Main layout ───────────────────────────────────────────────────────────────
chat_col, order_col = st.columns([5, 2], gap="large")


# ── Chat column ───────────────────────────────────────────────────────────────
with chat_col:
    st.markdown('<div class="section-label">💬 Chat with your Food Agent</div>', unsafe_allow_html=True)

    # Suggestion pills
    suggestions = [
        "🍕 Order a pizza for dinner",
        "🥗 Something light and healthy",
        "🍔 Best burger nearby",
        "🍜 Spicy noodles for lunch",
        "🧆 Vegetarian thali",
        "🍣 Sushi platter for two",
        "🍛 Biryani with raita",
        "🥤 Add a cold drink",
    ]
    st.markdown('<div class="section-label" style="margin-top:4px;">Quick prompts</div>', unsafe_allow_html=True)
    pill_cols = st.columns(4)
    for i, sug in enumerate(suggestions[:4]):
        with pill_cols[i]:
            if st.button(sug, key=f"pill_{i}", use_container_width=True):
                st.session_state["prefill"] = sug

    # Chat history
    st.markdown('<div class="chat-scroll">', unsafe_allow_html=True)
    if not st.session_state.messages:
        st.markdown("""
        <div class="bubble-agent">
          <div class="agent-avatar">🍽️</div>
          <div class="btext">
            Hey there! 👋 I'm <strong>ForkAI</strong>, your personal food ordering agent.<br><br>
            Tell me what you're craving or describe your mood — I'll suggest dishes,
            build your order, and confirm everything before placing it.<br><br>
            <em>Try: "I want something spicy and vegetarian under ₹300"</em>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        chat_html = '<div class="chat-wrap">'
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                chat_html += f'<div class="bubble-user"><div class="btext">{msg["content"]}</div></div>'
            else:
                chat_html += f'<div class="bubble-agent"><div class="agent-avatar">🍽️</div><div class="btext">{msg["content"]}</div></div>'
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Input row
    prefill = st.session_state.pop("prefill", "")
    with st.form("chat_form", clear_on_submit=True):
        inp_col, btn_col = st.columns([5, 1])
        with inp_col:
            user_input = st.text_input(
                "Your message",
                value=prefill,
                placeholder="e.g. Order butter chicken and garlic naan for two…",
                label_visibility="collapsed",
            )
        with btn_col:
            submitted = st.form_submit_button("Send →")

    if submitted and user_input.strip():
        # Build user context string
        prefs = []
        if diet:       prefs.append("Diet: " + ", ".join(diet))
        if spice:      prefs.append(f"Spice: {spice}")
        if budget:     prefs.append(f"Budget: ₹{budget}")
        if location:   prefs.append(f"Location: {location}")
        pref_str = " | ".join(prefs) if prefs else "No specific preferences"

        st.session_state.messages.append({"role": "user", "content": user_input})

        # Initialise agent once
        if st.session_state.agent is None:
            st.session_state.agent = FoodOrderingAgent(
                model=ollama_model,
                host=ollama_host,
                preferences={
                    "diet": diet,
                    "spice": spice,
                    "budget": budget,
                    "location": location,
                }
            )

        with st.spinner("ForkAI is thinking…"):
            response, order_data = st.session_state.agent.chat(
                user_input, pref_str, st.session_state.messages[:-1]
            )

        st.session_state.messages.append({"role": "assistant", "content": response})

        if order_data:
            st.session_state.current_order = order_data
            st.session_state.orders_placed += 1
            st.session_state.total_spent += order_data.get("total", 0)
            st.session_state.order_history.append(order_data)

        st.rerun()


# ── Order panel ───────────────────────────────────────────────────────────────
with order_col:
    st.markdown('<div class="section-label">🛒 Current Order</div>', unsafe_allow_html=True)

    if st.session_state.current_order:
        order = st.session_state.current_order
        items_html = ""
        for item in order.get("items", []):
            items_html += f"""
            <div class="order-row">
              <span>{item['name']} <span style="color:#8A8580;font-size:0.8rem;">x{item.get('qty',1)}</span></span>
              <span>₹{item['price']}</span>
            </div>"""

        eta = order.get("eta", "30–40 min")
        restaurant = order.get("restaurant", "Local Kitchen")
        total = order.get("total", 0)
        delivery = order.get("delivery_fee", 30)

        st.markdown(f"""
        <div class="order-card">
          <h4>📦 {restaurant}</h4>
          {items_html}
          <div class="order-row" style="color:#8A8580;">
            <span>Delivery fee</span><span>₹{delivery}</span>
          </div>
          <div class="order-total">
            <span>Total</span><span>₹{total}</span>
          </div>
          <div class="status-badge">✓ Confirmed · ETA {eta}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("❌ Cancel Order", use_container_width=True):
            st.session_state.current_order = None
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Order cancelled. Let me know if you'd like to order something else! 🙂"
            })
            st.rerun()
    else:
        st.markdown("""
        <div class="order-card" style="text-align:center;padding:32px 20px;">
          <div style="font-size:2.4rem;margin-bottom:10px;">🍽️</div>
          <div style="color:#8A8580;font-size:0.9rem;">
            No active order.<br>Chat with ForkAI to get started!
          </div>
        </div>
        """, unsafe_allow_html=True)

    # Order history
    if st.session_state.order_history:
        st.markdown("---")
        st.markdown('<div class="section-label">📜 Order History</div>', unsafe_allow_html=True)
        for i, past in enumerate(reversed(st.session_state.order_history[-5:])):
            names = ", ".join(it["name"] for it in past.get("items", []))
            ts = past.get("timestamp", "")
            st.markdown(f"""
            <div style="background:var(--surface);border:1px solid var(--border);
                        border-radius:8px;padding:10px 14px;margin-bottom:8px;font-size:0.83rem;">
              <div style="font-weight:600;margin-bottom:3px;">{past.get('restaurant','Restaurant')}</div>
              <div style="color:#8A8580;">{names}</div>
              <div style="display:flex;justify-content:space-between;margin-top:6px;">
                <span style="color:var(--accent);">₹{past.get('total',0)}</span>
                <span style="color:#8A8580;">{ts}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)