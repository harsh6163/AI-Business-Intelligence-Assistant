import streamlit as st
from src.ai_engine import AIEngine


# ==========================================================
# Initialize Session State
# ==========================================================

def initialize_chat():

    defaults = {
        "messages": [],
        "ai_suggestions": [],
        "suggestions_generated": False
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


# ==========================================================
# Ask AI
# ==========================================================

def ask_ai(question, df):

    ai = AIEngine()

    history = []

    # Last 10 messages for context
    for msg in st.session_state.messages[-10:]:

        history.append(

            {
                "role": msg["role"],
                "content": msg["content"]
            }

        )

    answer = ai.ask(

        df=df,

        question=question,

        history=history

    )

    st.session_state.messages.append(

        {
            "role": "user",
            "content": question
        }

    )

    st.session_state.messages.append(

        {
            "role": "assistant",
            "content": answer
        }

    )


# ==========================================================
# Generate AI Suggestions
# ==========================================================

def generate_ai_suggestions(df):

    ai = AIEngine()

    with st.spinner("🧠 AI is studying your dataset..."):

        suggestions = ai.generate_suggestions(df)

    st.session_state.ai_suggestions = suggestions

    st.session_state.suggestions_generated = True


# ==========================================================
# Main Page
# ==========================================================

def show_ai_chat():

    st.title("🤖 AI Business Intelligence Assistant")

    if st.session_state.df is None:

        st.warning("⚠ Please upload a dataset first.")

        return

    df = st.session_state.df

    initialize_chat()

    st.markdown("---")

    st.subheader("✨ AI Suggested Questions")

    col1, col2 = st.columns([1,3])

    with col1:

        if st.button(

            "✨ Generate AI Suggestions",

            use_container_width=True,

            key="generate_ai"

        ):

            generate_ai_suggestions(df)

            st.rerun()

    with col2:

        st.info(
            "Generate smart business questions automatically based on the uploaded dataset."
        )

    if st.session_state.ai_suggestions:

        cols = st.columns(2)

        for i, question in enumerate(st.session_state.ai_suggestions):

            with cols[i % 2]:

                if st.button(

                    question,

                    key=f"suggestion_{i}",

                    use_container_width=True

                ):

                    ask_ai(question, df)

                    st.rerun()

    st.divider()

    st.subheader("💬 Conversation")

    if len(st.session_state.messages) == 0:

        st.info(
            "Start by clicking a suggested question or type your own below."
        )

    else:

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

    # ==========================================================
    # Chat Input
    # ==========================================================

    user_question = st.chat_input(
        "Ask anything about your business dataset..."
    )

    if user_question:

        # Save user message
        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_question
            }
        )

        # Show user message
        with st.chat_message("user"):
            st.markdown(user_question)

        # Generate AI response
        with st.chat_message("assistant"):

            with st.spinner("🧠 AI is analyzing your dataset..."):

                ai = AIEngine()

                history = []

                for msg in st.session_state.messages[:-1][-10:]:

                    history.append(
                        {
                            "role": msg["role"],
                            "content": msg["content"]
                        }
                    )

                try:

                    answer = ai.ask(
                        df=df,
                        question=user_question,
                        history=history
                    )

                except Exception as e:

                    answer = f"❌ AI Error\n\n{str(e)}"

            st.markdown(answer)

        # Save AI response
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        st.rerun()

    # ==========================================================
    # Sidebar
    # ==========================================================

    with st.sidebar:

        st.markdown("---")

        st.subheader("🤖 AI Assistant")

        st.metric(
            "Conversation Messages",
            len(st.session_state.messages)
        )

        st.metric(
            "AI Suggestions",
            len(st.session_state.ai_suggestions)
        )

        st.markdown("---")

        if st.button(
            "🔄 Regenerate Suggestions",
            use_container_width=True
        ):

            st.session_state.ai_suggestions = []

            generate_ai_suggestions(df)

            st.rerun()

        if st.button(
            "🗑 Clear Conversation",
            type="primary",
            use_container_width=True
        ):

            st.session_state.messages = []

            st.rerun()

        if st.button(
            "🧹 Reset AI Assistant",
            use_container_width=True
        ):

            st.session_state.messages = []
            st.session_state.ai_suggestions = []
            st.session_state.suggestions_generated = False

            st.rerun()

        st.markdown("---")

        st.caption("🚀 NexusBI AI")
        st.caption("Enterprise Business Intelligence Platform")