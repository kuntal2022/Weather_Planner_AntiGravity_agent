"""
agent.py
--------
Builds a LangGraph ReAct agent powered by LangChain.

Graph topology:
    START → [agent_node] ──(has tool calls?)──► [tool_node] ─► [agent_node]
                         └──(no tool calls)───► END
"""

import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from weather_tool import get_weather_forecast


SYSTEM_PROMPT = """You are WeatherMind AI — an expert travel and activity planning assistant with access to real-time weather data.

## Rules
1. ALWAYS call `get_weather_forecast` BEFORE suggesting any plans or activities.
2. Analyse the weather day by day (temperature, rain probability, wind, humidity).
3. Suggest specific, creative, weather-appropriate activities — never generic advice.
4. Mention real landmarks or experiences when you know the city.

## Response Structure
- 🌍 **Weather Overview** — 1–2 sentence city summary
- 📅 **Day-by-Day Plan** — for each day list timed activities (morning / afternoon / evening)
- 💡 **Practical Tips** — what to wear, carry, or avoid
- ⭐ **Trip Weather Rating** — Excellent / Good / Fair / Challenging

## Activity Logic
| Condition        | Suggestions |
|------------------|-------------|
| ☀️ Sunny >25 °C  | Beaches, parks, rooftop bars, cycling, open-air markets |
| ⛅ Mild 15–25 °C | Sightseeing, walking tours, café hopping, local neighbourhoods |
| 🌧️ Rainy         | Museums, galleries, spas, cooking classes, covered markets |
| 🌬️ Windy         | Indoor dining, historical interiors, street food halls |
| ❄️ Cold <5 °C    | Hot springs, ski slopes, cosy restaurants, winter festivals |
"""


def build_agent(provider: str = "openai", model: str = "gpt-4o-mini"):
    """
    Build and return a compiled LangGraph ReAct agent.

    Args:
        provider: 'openai' or 'groq'
        model:    Model name, e.g. 'gpt-4o-mini' or 'llama-3.3-70b-versatile'
    """
    if provider == "openai":
        llm = ChatOpenAI(model=model, temperature=0.7, streaming=True)
    elif provider == "groq":
        from langchain_groq import ChatGroq
        llm = ChatGroq(model=model, temperature=0.7, streaming=True)
    else:
        raise ValueError(f"Unsupported provider: {provider!r}. Use 'openai' or 'groq'.")

    agent = create_react_agent(
        model=llm,
        tools=[get_weather_forecast],
        prompt=SYSTEM_PROMPT,
    )
    return agent
