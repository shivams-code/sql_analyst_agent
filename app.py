import streamlit as st
from agents.data_agent import data_agent
from langchain_core.messages import HumanMessage

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SQL Analyst Agent",
    page_icon="🤖",
    layout="wide"
)

# ============================================================
# APP HEADER
# ============================================================

st.title("🤖 SQL Analyst Agent")
st.caption("AI-powered SQL analysis and ETL assistant")

st.divider()

# ============================================================
# INITIALIZE CHAT HISTORY
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# ============================================================
# DISPLAY CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ============================================================
# USER INPUT
# ============================================================

user_input = st.chat_input(
    "Ask a question about your database or perform ETL..."
)

if user_input:

    # Display user message
    st.chat_message("user").markdown(user_input)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    # ========================================================
    # INVOKE DATA AGENT
    # ========================================================

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your request..."):

            try:

                response = data_agent.invoke(
                    {
                        "messages": [
                            HumanMessage(content=user_input)
                        ],
                        "route_response": ""
                    }
                )

                last_response = response["messages"][-1]

                # Handle nested agent responses
                if isinstance(last_response, dict):

                    if "final_answer" in last_response:
                        assistant_response = last_response["final_answer"]

                    elif "messages" in last_response:

                        nested_last_message = last_response["messages"][-1]

                        if isinstance(nested_last_message, dict):
                            assistant_response = nested_last_message.get(
                                "content", ""
                            )
                        else:
                            assistant_response = nested_last_message.content

                    else:
                        assistant_response = str(last_response)

                else:
                    assistant_response = last_response.content

                if not assistant_response:
                    assistant_response = "The agent completed the request but returned no response."

                st.markdown(assistant_response)

            except Exception as e:

                assistant_response = (
                    "❌ An error occurred while processing your request. "
                    "Please check the application logs."
                )

                st.error(assistant_response)

                print(f"Application Error: {e}")

    # ========================================================
    # SAVE ASSISTANT RESPONSE
    # ========================================================

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_response
        }
    )