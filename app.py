import streamlit as st
from dotenv import load_dotenv
import os
import requests

from langchain_mistralai import ChatMistralAI
from langchain.tools import tool
from tavily import TavilyClient
from langchain.agents import create_agent


# =========================================================
# ENVIRONMENT
# =========================================================

load_dotenv()


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="City AI Agent",
    page_icon="🌆",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "tool_history" not in st.session_state:
    st.session_state.tool_history = []

if "agent" not in st.session_state:
    st.session_state.agent = None


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    /* Main application */
    .stApp {
        background-color: #0f172a;
    }

    /* Header */
    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 17px;
        margin-bottom: 25px;
    }

    /* Chat cards */
    .user-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        padding: 15px 18px;
        border-radius: 14px;
        margin: 12px 0;
    }

    .assistant-card {
        background-color: #172554;
        border: 1px solid #1e40af;
        padding: 15px 18px;
        border-radius: 14px;
        margin: 12px 0;
    }

    /* Tool cards */
    .tool-card {
        background-color: #132e24;
        border: 1px solid #166534;
        padding: 10px 14px;
        border-radius: 10px;
        margin: 8px 0;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #111827;
    }

    /* Buttons */
    .stButton button {
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# WEATHER TOOL
# =========================================================

@tool
def get_weather(city: str) -> str:
    """Get the current weather of a city in India."""

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        return "OpenWeather API key is missing."

    url = (
        "https://api.openweathermap.org/data/2.5/weather"
        f"?q={city},IN"
        f"&appid={api_key}"
        "&units=metric"
    )

    try:

        response = requests.get(
            url,
            timeout=10
        )

        data = response.json()

        if str(data.get("cod")) != "200":
            return (
                f"Could not get weather: "
                f"{data.get('message', 'Unknown error')}"
            )

        temp = data["main"]["temp"]
        description = data["weather"][0]["description"]

        return (
            f"Weather in {city}: "
            f"{description}, {temp}°C"
        )

    except Exception as e:

        return f"Weather service error: {str(e)}"


# =========================================================
# NEWS TOOL
# =========================================================

@tool
def get_news(city: str) -> str:
    """Get the latest news about a city."""

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return "Tavily API key is missing."

    try:

        client = TavilyClient(
            api_key=api_key
        )

        response = client.search(
            query=f"latest news in {city}",
            search_depth="basic",
            max_results=3
        )

        results = response.get(
            "results",
            []
        )

        if not results:
            return f"No recent news found for {city}."

        news = []

        for result in results:

            title = result.get(
                "title",
                "No title"
            )

            url = result.get(
                "url",
                ""
            )

            content = result.get(
                "content",
                ""
            )

            news.append(
                f"📰 {title}\n"
                f"🔗 {url}\n"
                f"📝 {content[:250]}..."
            )

        return (
            f"Latest news in {city}:\n\n"
            + "\n\n".join(news)
        )

    except Exception as e:

        return f"News service error: {str(e)}"


# =========================================================
# CREATE AGENT
# =========================================================

def build_agent():

    llm = ChatMistralAI(
        model="mistral-small-2506"
    )

    agent = create_agent(
        llm,
        tools=[
            get_weather,
            get_news
        ],
        system_prompt="""
You are a helpful City AI Assistant.

You can answer general questions.

Use the weather tool when the user asks
about current weather.

Use the news tool when the user asks
about latest news.

Give clear and concise answers.
"""
    )

    return agent


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## ⚙️ Agent Settings")

    st.divider()

    st.markdown("### 🛠️ Available Tools")

    st.success("🌦️ Weather")
    st.success("📰 Latest News")

    st.divider()

    st.markdown("### 🔐 Tool Access")

    allow_tools = st.toggle(
        "Allow Agent to use tools",
        value=True
    )

    if allow_tools:

        st.success("🔓 Tools enabled")

    else:

        st.warning("🔒 Tools disabled")

    st.divider()

    st.markdown("### 📊 Agent Status")

    if allow_tools:
        st.success("🟢 Ready")
    else:
        st.warning("🟡 Tools disabled")

    st.divider()

    st.markdown("### 📌 Tool History")

    if not st.session_state.tool_history:

        st.caption(
            "No tools used yet."
        )

    else:

        for tool_name in st.session_state.tool_history:

            if tool_name == "get_weather":

                st.write("🌦️ Weather")

            elif tool_name == "get_news":

                st.write("📰 News")

            else:

                st.write(
                    f"🔧 {tool_name}"
                )

    st.divider()

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.tool_history = []

        st.rerun()


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🌆 City AI Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent assistant for weather, news '
    'and city information.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# STATUS
# =========================================================

if allow_tools:

    st.info(
        "🔓 Weather and News tools are available."
    )

else:

    st.warning(
        "🔒 Tool access is currently disabled."
    )


# =========================================================
# WELCOME MESSAGE
# =========================================================

if not st.session_state.messages:

    st.markdown(
        """
        <div class="assistant-card">

        🤖 <b>Welcome to City AI Agent!</b>

        <br><br>

        I can help you with:

        <br><br>

        🌦️ Current weather<br>
        📰 Latest city news<br>
        🌍 General city questions

        <br><br>

        Try asking:

        <br>

        <i>"What is the weather in Bangalore?"</i>

        <br>

        <i>"What is the latest news in Mumbai?"</i>

        </div>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    if message["role"] == "user":

        st.markdown(
            f"""
            <div class="user-card">

            👤 <b>You</b>

            <br><br>

            {message["content"]}

            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="assistant-card">

            🤖 <b>City AI</b>

            <br><br>

            {message["content"]}

            </div>
            """,
            unsafe_allow_html=True
        )


# =========================================================
# CHAT INPUT
# =========================================================

query = st.chat_input(
    "Ask about weather, news or a city..."
)


# =========================================================
# PROCESS QUERY
# =========================================================

if query:

    # -----------------------------------------
    # Save user message
    # -----------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    # -----------------------------------------
    # Display user message
    # -----------------------------------------

    st.markdown(
        f"""
        <div class="user-card">

        👤 <b>You</b>

        <br><br>

        {query}

        </div>
        """,
        unsafe_allow_html=True
    )


    # =====================================================
    # TOOL ACCESS
    # =====================================================

    if not allow_tools:

        tools = []

    else:

        tools = [
            get_weather,
            get_news
        ]


    # =====================================================
    # CREATE AGENT
    # =====================================================

    try:

        with st.spinner(
            "🤖 Agent is thinking..."
        ):

            llm = ChatMistralAI(
                model="mistral-small-2506"
            )

            agent = create_agent(
                llm,
                tools=tools,
                system_prompt="""
You are a helpful City AI Assistant.

You can answer general questions.

Use the weather tool when the user
asks about current weather.

Use the news tool when the user
asks about latest news.

Give clear and concise answers.
"""
            )


            # ---------------------------------------------
            # Invoke agent
            # ---------------------------------------------

            result = agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": query
                        }
                    ]
                }
            )


        # =================================================
        # DETECT TOOL USAGE
        # =================================================

        for message in result.get(
            "messages",
            []
        ):

            if hasattr(
                message,
                "tool_calls"
            ):

                for tool_call in message.tool_calls:

                    tool_name = tool_call.get(
                        "name"
                    )

                    if (
                        tool_name
                        and tool_name
                        not in st.session_state.tool_history
                    ):

                        st.session_state.tool_history.append(
                            tool_name
                        )


        # =================================================
        # FINAL RESPONSE
        # =================================================

        answer = result[
            "messages"
        ][-1].content


        # =================================================
        # DISPLAY RESPONSE
        # =================================================

        st.markdown(
            f"""
            <div class="assistant-card">

            🤖 <b>City AI</b>

            <br><br>

            {answer}

            </div>
            """,
            unsafe_allow_html=True
        )


        # -----------------------------------------------
        # Save response
        # -----------------------------------------------

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )


        # -----------------------------------------------
        # Refresh sidebar
        # -----------------------------------------------

        st.rerun()


    except Exception as e:

        st.error(
            "❌ Something went wrong."
        )

        st.exception(e)