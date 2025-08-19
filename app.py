import streamlit as st
from openai import OpenAI

# ---------------------------
# Configuration and Utilities
# ---------------------------

APP_TITLE = "🤖 Programming Joke Bot"
APP_DESCRIPTION = "Tell me a topic, language, or tech, and I'll crack a clean programming joke about it."

DEFAULT_MODEL = "gpt-4"
ALLOWED_MODELS = ["gpt-4", "gpt-3.5-turbo"]


def get_client() -> OpenAI:
    # Uses environment variable OPENAI_API_KEY
    return OpenAI()


def get_system_messages(joke_style: str, max_words: int) -> list:
    # Per requirement: include "You are a helpful assistant." as the first system message
    base = [
        {"role": "system", "content": "You are a helpful assistant."},
        {
            "role": "system",
            "content": (
                "You specialize in telling short, clean programming jokes. "
                "Always keep jokes safe-for-work, inclusive, and friendly. "
                "Prefer concise, punchy delivery (1–3 sentences). "
                f"Target maximum length: {max_words} words. "
                f"Style preference: {joke_style}. "
                "If a user asks for non-joke content, gently pivot by replying with a relevant programming joke anyway."
            ),
        },
    ]
    return base


def build_messages(system_messages: list, chat_history: list) -> list:
    # Combine system messages with ongoing chat history
    return system_messages + chat_history


def generate_assistant_reply(
    client: OpenAI,
    model: str,
    temperature: float,
    messages: list,
) -> str:
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []  # list of dicts: {"role": "user"/"assistant", "content": str}


def clear_chat():
    st.session_state.messages = []


# ---------------------------
# Streamlit App
# ---------------------------

def sidebar():
    with st.sidebar:
        st.header("Settings")
        model = st.selectbox("Model", ALLOWED_MODELS, index=ALLOWED_MODELS.index(DEFAULT_MODEL))
        temperature = st.slider("Creativity (temperature)", min_value=0.0, max_value=1.0, value=0.7, step=0.05)
        max_words = st.slider("Max words", min_value=10, max_value=80, value=40, step=5)
        style = st.selectbox(
            "Joke style",
            [
                "One-liner",
                "Dad joke",
                "Pun-heavy",
                "Sarcastic (light, friendly)",
                "Haiku",
                "Explain-like-I'm-five",
            ],
            index=0,
        )

        st.markdown("---")
        if st.button("Clear chat"):
            clear_chat()
            st.experimental_rerun()

        st.caption("Tip: Use OPENAI_API_KEY environment variable to authenticate.")

    return model, temperature, max_words, style


def main():
    st.set_page_config(page_title="Programming Joke Bot", page_icon="🤖")
    st.title(APP_TITLE)
    st.write(APP_DESCRIPTION)

    init_session_state()
    model, temperature, max_words, style = sidebar()
    client = get_client()

    # Display existing conversation
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Chat input
    user_prompt = st.chat_input("Give me a topic (e.g., Python, recursion, bugs, cloud)...")
    if user_prompt:
        # Record user message
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.write(user_prompt)

        # Build and send to OpenAI
        system_messages = get_system_messages(style, max_words)
        messages = build_messages(system_messages, st.session_state.messages)

        try:
            assistant_text = generate_assistant_reply(
                client=client,
                model=model,
                temperature=temperature,
                messages=messages,
            )
        except Exception as e:
            assistant_text = "Oops! I couldn't reach the joke servers. Please check your API key and try again."
            st.error(str(e))

        # Show assistant reply and store
        with st.chat_message("assistant"):
            st.write(assistant_text)
        st.session_state.messages.append({"role": "assistant", "content": assistant_text})


if __name__ == "__main__":
    main()