"""
app.py
------
WeatherMind AI — Streamlit front-end.
Run with:  streamlit run app.py
"""

import json
import os

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

load_dotenv()

# ── Page config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="WeatherMind AI",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Premium CSS ───────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    font-family: 'Outfit', sans-serif !important;
    background: #080c17 !important;
    color: #e2e8f0 !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0d1224 !important;
    border-right: 1px solid rgba(99,102,241,0.2) !important;
}

/* Inputs & selects */
[data-testid="stTextInput"] input,
.stSelectbox > div > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(99,102,241,0.35) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* Chat input */
[data-testid="stChatInput"] textarea {
    background: rgba(255,255,255,0.04) !important;
    color: #e2e8f0 !important;
    border-radius: 14px !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 16px !important;
    margin: 6px 0 !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    border: none !important;
    border-radius: 10px !important;
    color: white !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99,102,241,0.4) !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.4); border-radius: 3px; }

/* Weather grid */
.weather-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(155px, 1fr));
    gap: 12px;
    margin: 16px 0;
}

.weather-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 16px 12px;
    text-align: center;
    backdrop-filter: blur(10px);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    animation: fadeUp 0.4s ease both;
}
.weather-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 30px rgba(0,0,0,0.4);
}

.weather-card.sunny    { border-color: rgba(251,191,36,0.35);  background: rgba(251,191,36,0.07); }
.weather-card.partly_cloudy { border-color: rgba(148,163,184,0.35); }
.weather-card.cloudy   { border-color: rgba(100,116,139,0.35); }
.weather-card.rainy    { border-color: rgba(59,130,246,0.35);  background: rgba(59,130,246,0.07); }
.weather-card.drizzle  { border-color: rgba(99,179,237,0.35);  background: rgba(99,179,237,0.06); }
.weather-card.stormy   { border-color: rgba(139,92,246,0.45);  background: rgba(139,92,246,0.08); }
.weather-card.snowy    { border-color: rgba(186,230,253,0.35); background: rgba(186,230,253,0.06); }
.weather-card.foggy    { border-color: rgba(148,163,184,0.3);  background: rgba(148,163,184,0.05); }

.card-day   { font-size: 0.75rem; font-weight: 600; color: #94a3b8; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 8px; }
.card-icon  { font-size: 2.4rem; margin: 4px 0; line-height: 1; }
.card-temps { font-size: 1.05rem; font-weight: 700; color: #f1f5f9; margin: 6px 0 2px; }
.card-desc  { font-size: 0.72rem; color: #94a3b8; text-transform: capitalize; margin-bottom: 10px; }
.card-meta  { font-size: 0.7rem; color: #64748b; display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; }

/* Hero banner */
.hero {
    background: linear-gradient(135deg,
        rgba(99,102,241,0.18) 0%,
        rgba(139,92,246,0.12) 50%,
        rgba(6,182,212,0.08) 100%);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 20px;
}
.hero h1 { font-size: 2rem; font-weight: 800; margin: 0;
    background: linear-gradient(135deg, #a5b4fc, #c4b5fd, #67e8f9);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.hero p  { color: #94a3b8; margin: 6px 0 0; font-size: 0.95rem; }

/* Section label */
.section-label {
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.12em;
    text-transform: uppercase; color: #6366f1; margin: 18px 0 8px;
}

/* Thinking badge */
.tool-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(99,102,241,0.12); border: 1px solid rgba(99,102,241,0.3);
    border-radius: 20px; padding: 4px 12px;
    font-size: 0.78rem; color: #a5b4fc; margin: 6px 0;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}
</style>
""",
    unsafe_allow_html=True,
)


# ── Helpers ───────────────────────────────────────────────────────────────────
def show_weather_cards(weather: dict) -> None:
    """Render weather forecast using st.columns — one card per column."""
    city     = weather.get("city", "")
    country  = weather.get("country", "")
    forecast = weather.get("forecast", [])
    if not forecast:
        return

    st.markdown(
        f"<div class='section-label'>📍 {city}, {country} — {weather['days']}-day forecast</div>",
        unsafe_allow_html=True,
    )

    cols = st.columns(len(forecast))
    for col, day in zip(cols, forecast):
        ctype    = day.get("condition", "unknown")
        rain_str = f"<span>🌧️ {day['rain_total_mm']} mm</span>" if day['rain_total_mm'] > 0 else ""
        with col:
            st.markdown(
                f"""
<div class="weather-card {ctype}">
  <div class="card-day">{day['day_name']}</div>
  <div class="card-icon">{day['icon']}</div>
  <div class="card-temps">{day['temp_min']}° / {day['temp_max']}°C</div>
  <div class="card-desc">{day['description']}</div>
  <div class="card-meta">
    <span>💧 {day['humidity']}%</span>
    <span>🌬️ {day['wind_kmh']} km/h</span>
    {rain_str}
  </div>
</div>""",
                unsafe_allow_html=True,
            )


def extract_weather(messages) -> dict | None:
    """Pull weather JSON from the last ToolMessage in a message list."""
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            try:
                data = json.loads(msg.content)
                if "forecast" in data:
                    return data
            except Exception:
                pass
    return None


# ── Session state ─────────────────────────────────────────────────────────────
if "lc_messages"   not in st.session_state:
    st.session_state.lc_messages   = []   # LangChain message objects
if "display_msgs"  not in st.session_state:
    st.session_state.display_msgs  = []   # {"role": ..., "content": ...}
if "weather_data"  not in st.session_state:
    st.session_state.weather_data  = None
if "agent"         not in st.session_state:
    st.session_state.agent         = None


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<h2 style='font-family:Outfit;font-weight:800;font-size:1.3rem;"
        "background:linear-gradient(135deg,#a5b4fc,#c4b5fd);"
        "-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:4px'>"
        "⚙️ Settings</h2>",
        unsafe_allow_html=True,
    )

    provider = st.selectbox("🤖 LLM Provider", ["openai", "groq"], index=0)

    model_options = {
        "openai": ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"],
        "groq":   ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"],
    }
    model = st.selectbox("🧠 Model", model_options[provider])


    owm_key = st.text_input(
        "🌦️ OpenWeatherMap Key",
        value=os.getenv("OPENWEATHERMAP_API_KEY", ""),
        type="password",
    )
    if owm_key:
        os.environ["OPENWEATHERMAP_API_KEY"] = owm_key

    st.divider()

    if st.button("🚀 Initialize Agent"):
        with st.spinner("Building LangGraph agent…"):
            try:
                from agent import build_agent
                st.session_state.agent = build_agent(provider=provider, model=model)
                st.success(f"Agent ready! ({provider} / {model})")
            except Exception as exc:
                st.error(f"Error: {exc}")

    st.divider()
    st.markdown("<div class='section-label'>💡 Try these</div>", unsafe_allow_html=True)
    examples = [
        "Plan my weekend in Mumbai 🇮🇳",
        "3-day trip to Tokyo 🇯🇵",
        "What to do in Paris this week? 🇫🇷",
        "Outdoor activities in New York 🗽",
        "Is London good for sightseeing? 🇬🇧",
    ]
    for ex in examples:
        if st.button(ex, key=f"ex_{ex}"):
            st.session_state["prefill"] = ex

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.lc_messages  = []
        st.session_state.display_msgs = []
        st.session_state.weather_data = None
        st.rerun()

    st.markdown(
        "<div style='font-size:0.72rem;color:#475569;margin-top:12px'>"
        "Built with LangChain · LangGraph · OpenWeatherMap · Streamlit</div>",
        unsafe_allow_html=True,
    )


# ── Main layout ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
        <h1>🌤️ WeatherMind AI</h1>
        <p>Ask me to plan your trip or suggest activities — I'll check the real-time forecast first!</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Weather panel (shown once data is available)
if st.session_state.weather_data:
    show_weather_cards(st.session_state.weather_data)
    st.divider()

# Chat history
for msg in st.session_state.display_msgs:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
prefill = st.session_state.pop("prefill", "")
user_input = st.chat_input(
    "Ask me anything — e.g. 'Plan 3 days in Bali 🌴'",
    key="chat_input",
) or (prefill if prefill else None)

if user_input:
    # Guard: agent must be initialized
    if st.session_state.agent is None:
        st.warning("⚠️ Please click **Initialize Agent** in the sidebar first.")
        st.stop()

    # Show user message
    st.session_state.display_msgs.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Append to LangChain history
    st.session_state.lc_messages.append(HumanMessage(content=user_input))

    # Stream agent response
    with st.chat_message("assistant"):
        status_box   = st.empty()
        response_box = st.empty()
        full_text    = ""

        try:
            for chunk in st.session_state.agent.stream(
                {"messages": st.session_state.lc_messages},
                stream_mode="updates",
            ):
                # Tool execution node
                if "tools" in chunk:
                    tool_msgs = chunk["tools"]["messages"]
                    for tm in tool_msgs:
                        if isinstance(tm, ToolMessage):
                            status_box.markdown(
                                '<div class="tool-badge">🌐 Fetching live weather data…</div>',
                                unsafe_allow_html=True,
                            )
                            try:
                                data = json.loads(tm.content)
                                if "forecast" in data:
                                    st.session_state.weather_data = data
                                    st.session_state.lc_messages.append(tm)
                            except Exception:
                                pass

                # Agent (LLM) node
                if "agent" in chunk:
                    for am in chunk["agent"]["messages"]:
                        if isinstance(am, AIMessage) and am.content:
                            full_text += am.content
                            response_box.markdown(full_text + "▌")
                            st.session_state.lc_messages.append(am)

            status_box.empty()
            response_box.markdown(full_text)

        except Exception as exc:
            full_text = f"❌ Agent error: {exc}"
            response_box.markdown(full_text)

    st.session_state.display_msgs.append({"role": "assistant", "content": full_text})

    # Refresh so weather cards appear at the top
    st.rerun()
