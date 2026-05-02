# 🌤️ WeatherMind AI

An intelligent travel and activity planner powered by **LangChain**, **LangGraph**, and **OpenAI / Groq** — with a beautiful **Streamlit** UI.

Ask it anything like *"Plan my 3-day trip to Tokyo"* and it will:
1. Fetch the **real-time weather forecast** (OpenWeatherMap)
2. Analyse conditions day-by-day
3. Suggest **specific, weather-appropriate activities** with timings

---

## 🏗️ Architecture

```
User Input (Streamlit)
        │
        ▼
 ┌─────────────────────────────────────────┐
 │          LangGraph ReAct Agent          │
 │                                         │
 │  START → [agent_node] ──────────────►  │
 │               │   has tool calls?       │
 │               ▼                         │
 │          [tool_node]                    │
 │      get_weather_forecast()             │
 │               │                         │
 │               └──► [agent_node] ──► END│
 └─────────────────────────────────────────┘
        │
        ▼
 Streamlit renders weather cards + AI response
```

**Stack:**
| Layer | Technology |
|-------|-----------|
| LLM   | OpenAI `gpt-4o-mini` or Groq `llama-3.3-70b` |
| Agent | LangGraph `create_react_agent` |
| Tools | LangChain `@tool` decorator |
| Weather API | OpenWeatherMap Forecast 5-day |
| UI    | Streamlit |
| Pkg Manager | `uv` |

---

## 📁 Project Structure

```
AntiGravity/
├── app.py            ← Streamlit UI (run this)
├── agent.py          ← LangGraph ReAct agent builder
├── weather_tool.py   ← LangChain @tool for OpenWeatherMap
├── requirements.txt  ← Python dependencies
├── .env              ← Your API keys (never commit!)
├── .env.example      ← Template for .env
├── .gitignore
└── README.md
```

---

## 🚀 Setup — Step by Step

### Step 1 — Install `uv`

`uv` is a blazing-fast Python package manager (replaces pip + venv).

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify:
```bash
uv --version
```

---

### Step 2 — Create the Virtual Environment

```bash
cd AntiGravity
uv venv
```

This creates a `.venv/` folder inside the project.

---

### Step 3 — Activate the Virtual Environment

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

Your prompt should now show `(.venv)`.

---

### Step 4 — Install Dependencies

```bash
uv pip install -r requirements.txt
```

This installs LangChain, LangGraph, Streamlit, and all other packages.

---

### Step 5 — Get Your API Keys

#### 🔑 OpenAI API Key
1. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Click **Create new secret key**
3. Copy the key (shown only once)

#### 🔑 Groq API Key (free, fast — alternative to OpenAI)
1. Go to [https://console.groq.com/keys](https://console.groq.com/keys)
2. Click **Create API Key**
3. Copy the key

#### 🌦️ OpenWeatherMap API Key (free)
1. Sign up at [https://openweathermap.org/api](https://openweathermap.org/api)
2. Go to **API Keys** tab in your account
3. Copy the default key (or create a new one)
4. ⚠️ New keys take **10–15 minutes** to activate

---

### Step 6 — Configure `.env`

Copy the example file:
```bash
cp .env.example .env
```

Then edit `.env` and fill in your keys:
```env
OPENAI_API_KEY=sk-...your-openai-key...
GROQ_API_KEY=gsk_...your-groq-key...
OPENWEATHERMAP_API_KEY=...your-owm-key...
```

> ⚠️ Never commit `.env` to Git — it's already in `.gitignore`.

---

### Step 7 — Run the App

```bash
streamlit run app.py
```

The app will open at **http://localhost:8501**

---

## 🎯 How to Use

1. Open the app in your browser
2. In the **sidebar**, enter your API keys (or they are loaded from `.env`)
3. Select your **LLM provider** (OpenAI or Groq) and **model**
4. Click **🚀 Initialize Agent**
5. Type your question in the chat, e.g.:
   - *"Plan my weekend in Mumbai"*
   - *"What should I do in Paris for 4 days?"*
   - *"Is it a good week for outdoor activities in New York?"*
6. The agent will fetch live weather and generate a day-by-day plan!

---

## 💡 Example Prompts

| Prompt | What happens |
|--------|-------------|
| `Plan 3 days in Tokyo 🇯🇵` | Fetches 3-day forecast, suggests temples, ramen, markets |
| `Weekend in Bali — outdoor or indoor?` | Checks rain, suggests beaches or wellness spas |
| `Family trip to London for 5 days` | Day-by-day plan with museums, parks, and weather tips |
| `Is Dubai good for sightseeing this week?` | Weather overview + timing recommendations |

---

## 🔧 Troubleshooting

| Problem | Fix |
|---------|-----|
| `OPENWEATHERMAP_API_KEY` error | New keys take ~15 min to activate |
| `City not found` error | Try full city name, e.g. `New York` not `NY` |
| Agent not responding | Make sure you clicked **Initialize Agent** |
| Groq model error | Check [Groq model list](https://console.groq.com/docs/models) for available models |
| `uv` not found | Re-run the install script from Step 1 |

---

## 📦 Dependencies

```
langchain        ← LLM orchestration framework
langchain-openai ← OpenAI LLM integration
langchain-groq   ← Groq LLM integration
langchain-core   ← Core abstractions (@tool, messages)
langgraph        ← Agent graph (ReAct loop)
streamlit        ← Web UI
requests         ← HTTP calls to weather API
python-dotenv    ← Load .env variables
```
