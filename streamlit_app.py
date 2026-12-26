import streamlit as st
from pathlib import Path
from hybrid_rag import answer_question, load_vector_store

# Step 1: Page configuration
st.set_page_config(
    page_title="TN Paddy Schemes Assistant",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

ASSETS = Path(__file__).resolve().parent / "assets"


# Step 2: Cache the vector store
@st.cache_resource
def get_vector_store():
    return load_vector_store()


# Step 3: Sidebar retrieval settings
st.sidebar.markdown("""
<div style="
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 24px;
    font-weight: 800;
    color: #14532D;
    margin-bottom: 12px;
">
    <span style="
        background: #075E34;
        color: #FFDF00;
        font-family: 'Segoe UI Symbol', sans-serif;
        font-size: 26px;
        width: 36px;
        height: 36px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    ">&#9881;&#65038;</span>
    Retrieval Settings
</div>
""", unsafe_allow_html=True)

use_vector = st.sidebar.toggle(
    "**Enable Vector RAG**",
    value=True,
    help="Retrieve relevant document chunks from FAISS."
)

use_graph = st.sidebar.toggle(
    "**Enable Knowledge Graph**",
    value=True,
    help="Retrieve entities and relationships from Neo4j."
)

show_sources = st.sidebar.toggle(
    "**Show Retrieved Sources**",
    value=True,
    help="Display retrieved vector chunks and graph triples."
)

st.sidebar.divider()


# Step 4: Active retrieval mode
if use_vector and use_graph:
    mode = "Hybrid RAG"
elif use_vector:
    mode = "Vector RAG"
elif use_graph:
    mode = "Knowledge Graph RAG"
else:
    mode = "Retrieval Disabled"

mode_background = "#075E34" if use_vector or use_graph else "#8F1520"

st.sidebar.markdown(
    f"""
    <div style="background: {mode_background}; padding: 16px;
                border-radius: 12px; text-align: center;
                margin-bottom: 16px;">
        <div style="color: white; font-size: 17px; font-weight: 700;
                    margin-bottom: 6px;">Active Retrieval Mode</div>
        <div style="color: #FFDF00; font-size: 22px; font-weight: 800;">
            {mode}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# Step 5: Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Step 6: Clear chat button
if st.sidebar.button(
    "🗑️ Clear Chat", type="primary", width="stretch"
):
    st.session_state.messages = []


# Step 7: Function to display existing chat messages
def display_message(message):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            st.caption(
                f'Mode: {message["mode"]} | '
                f'Vector chunks: {len(message["vector_sources"])} | '
                f'Graph schemes: {len(message["graph_sources"])}'
            )

            if show_sources:

                if message["vector_sources"]:

                    with st.expander("📄 Vector Sources"):

                        for i, source in enumerate(
                            message["vector_sources"], start=1
                        ):
                            st.markdown(f"**Vector {i}**")
                            st.write(source)
                            st.divider()

                if message["graph_sources"]:

                    with st.expander("🔗 Knowledge Graph Triples"):

                        for i, record in enumerate(
                            message["graph_sources"], start=1
                        ):

                            st.markdown(
                                f'**Graph {i}: {record["scheme"]}**'
                            )

                            for relationship in record["relationships"]:

                                relation, target = relationship.split(": ", 1)

                                st.write(
                                    f'{record["scheme"]} - '
                                    f'{relation} - {target}'
                                )

                            st.divider()


# Step 8: Farmer slogan above the three-column layout
st.markdown("""
<style>
.block-container {
    padding-top: 3.2rem;
}
</style>
<div style="background: #075E34; border-radius: 12px;
            padding: 10px 15px; margin-bottom: 12px; text-align: center;">
    <div style="font-size: 21px; font-weight: 800; color: #FFDF00;">
        🌾 Empowering Farmers, Enriching Harvests
    </div>
    <div style="font-size: 14px; color: white;">
        Connecting every paddy farmer to the right information and schemes.
    </div>
</div>
""", unsafe_allow_html=True)

# Display the two local images around the existing chatbot
left, center, right = st.columns([1, 2.5, 1], gap="medium")

with left:
    farmer_image = ASSETS / "paddy_farmer.png"
    if farmer_image.exists():
        st.image(str(farmer_image), width="stretch")
    else:
        st.warning("Missing assets/paddy_farmer.png")

    # India rice production facts (2024-25)
    st.markdown("""
    <div style="background: #075E34; color: white; border-radius: 14px;
                padding: 15px; line-height: 1.4; margin-top: 6px;">
        <div style="font-size: 16px; font-weight: 800;">🇮🇳 INDIA</div>
        <div style="color: #FFDF00; font-size: 38px; font-weight: 800;">#1</div>
        <div style="font-size: 16px; font-weight: 700;">Global rice production</div>
        <div style="font-size: 13px; color: #DAF9AF;">2024–25 · Milled rice basis</div>
        <hr style="border: 0; border-top: 1px solid #80B58E; margin: 12px 0;">
        <div style="color: #FFDF00; font-size: 22px; font-weight: 800;">15.02 crore tonnes</div>
        <div style="font-size: 14px;">Rice produced</div>
        <div style="color: #FFDF00; font-size: 22px; font-weight: 800; margin-top: 9px;">5.13 crore hectares</div>
        <div style="font-size: 14px;">Area under rice cultivation</div>
        <div style="font-size: 12px; margin-top: 12px;">
            Sources: <a href="https://apps.fas.usda.gov/PSDOnline/Circulars/2026/12/Grain.pdf#page=20"
                        style="color: #DAF9AF;" target="_blank" rel="noopener noreferrer">USDA</a> ·
            <a href="https://desagri.gov.in/wp-content/uploads/2024/11/Agricultural-Statisitcs-at-a-Glance-2024-25_%E0%A4%95%E0%A5%83%E0%A4%B7%E0%A4%BF-%E0%A4%B8%E0%A4%BE%E0%A4%82%E0%A4%96%E0%A5%8D%E0%A4%AF%E0%A4%BF%E0%A4%95%E0%A5%80-%E0%A4%8F%E0%A4%95-%E0%A4%9D%E0%A4%B2%E0%A4%95-2024%E2%80%9325.pdf#page=80"
               style="color: #DAF9AF;" target="_blank" rel="noopener noreferrer">Govt. of India (DA&amp;FW)</a>
        </div>
    </div>
    """, unsafe_allow_html=True)


with right:
    field_image = ASSETS / "paddy_field.png"
    if field_image.exists():
        st.image(str(field_image), width="stretch")
    else:
        st.warning("Missing assets/paddy_field.png")

    # Tamil Nadu rice production facts (2024-25)
    st.markdown("""
    <div style="background: #075E34; color: white; border-radius: 14px;
                padding: 15px; line-height: 1.4; margin-top: 6px;">
        <div style="font-size: 16px; font-weight: 800;">🌾 TAMIL NADU</div>
        <div style="color: #FFDF00; font-size: 38px; font-weight: 800;">#10</div>
        <div style="font-size: 16px; font-weight: 700;">Rice production in India</div>
        <div style="font-size: 13px; color: #DAF9AF;">2024–25 · Share of India: 4.72%</div>
        <hr style="border: 0; border-top: 1px solid #80B58E; margin: 12px 0;">
        <div style="color: #FFDF00; font-size: 22px; font-weight: 800;">70.9 lakh tonnes</div>
        <div style="font-size: 14px;">Rice produced</div>
        <div style="color: #FFDF00; font-size: 22px; font-weight: 800; margin-top: 9px;">21.6 lakh hectares</div>
        <div style="font-size: 14px;">Area under rice cultivation</div>
        <div style="font-size: 12px; margin-top: 12px;">
            Source: <a href="https://desagri.gov.in/wp-content/uploads/2024/11/Agricultural-Statisitcs-at-a-Glance-2024-25_%E0%A4%95%E0%A5%83%E0%A4%B7%E0%A4%BF-%E0%A4%B8%E0%A4%BE%E0%A4%82%E0%A4%96%E0%A5%8D%E0%A4%AF%E0%A4%BF%E0%A4%95%E0%A5%80-%E0%A4%8F%E0%A4%95-%E0%A4%9D%E0%A4%B2%E0%A4%95-2024%E2%80%9325.pdf#page=80" style="color: #DAF9AF;"
                       target="_blank" rel="noopener noreferrer">Agricultural Statistics at a Glance (Table 2.4b)</a>
        </div>
    </div>
    """, unsafe_allow_html=True)



# Step 9: Central chatbot
with center:

    # Keep the welcome header; make it smaller during a conversation.
    has_messages = bool(st.session_state.messages)

    header_padding = "12px" if has_messages else "25px"
    title_size = "26px" if has_messages else "44px"
    header_margin = "4px" if has_messages else "20px"

    st.markdown(f"""
    <style>
    [class*="st-key-latest_response_"] {{
        background-color: #FFFDF2;
        border-radius: 12px;
    }}
    </style>
    <div style="
        background: linear-gradient(135deg, #064E3B, #15803D);
        padding: {header_padding};
        border-radius: 16px;
        text-align: center;
        margin-bottom: {header_margin};
    ">
        <h1 style="color: #FFDF00; font-size: {title_size}; padding: 0; margin: 0;">
            🌾 TN Paddy Schemes Assistant
        </h1>
        <p style="color: white; margin: 8px 0 0;">
            Hybrid RAG | FAISS + Neo4j + OpenAI
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Keep the chat input inline and show suggestions only before
    # the first question.
    with st.container(border=True):

        if not has_messages:
            st.subheader("How can I help you?")
            st.caption(
                "Explore paddy schemes, subsidies, eligibility "
                "and contact officials."
            )

        if not use_vector and not use_graph:
            st.warning("Enable at least one retrieval method.")

        question = st.chat_input(
            "Ask about Tamil Nadu paddy schemes...",
            disabled=not use_vector and not use_graph
        )

        if not has_messages and not question:
            st.markdown("**💡 Suggested Questions**")
            st.write("- What subsidies are available for paddy seeds?")
            st.write("- Who is eligible for the Seed Village Scheme?")
            st.write("- What agricultural machinery subsidies are available?")

    # Step 10: Process a new question immediately below the input.
    if question:

        user_message = {
            "role": "user",
            "content": question
        }

        display_message(user_message)

        with st.spinner("Retrieving information and generating answer..."):

            vector_store = None

            if use_vector:
                vector_store = get_vector_store()

            result = answer_question(
                question,
                use_vector=use_vector,
                use_graph=use_graph,
                vector_store=vector_store
            )

        assistant_message = {
            "role": "assistant",
            "content": result["answer"],
            "mode": mode,
            "vector_sources": result["vector_sources"],
            "graph_sources": result["graph_sources"]
        }

        # Save the complete question-answer pair before refreshing the UI.
        st.session_state.messages.extend([user_message, assistant_message])
        st.rerun()

    # Step 11: Display the latest conversation above all other content.
    if st.session_state.messages:

        latest_messages = st.session_state.messages[-2:]

        for message in latest_messages:
            if message["role"] == "user":
                display_message(message)
            else:
                st.markdown("**Latest response**")

                # Long answers scroll inside this panel.
                # A new key ensures new answers start at the top.
                with st.container(
                    height=420,
                    border=True,
                    key=f"latest_response_{len(st.session_state.messages)}",
                    autoscroll=False
                ):
                    display_message(message)

    # Keep the original source link and scheme verification notice.
    st.markdown(
        "[Source: TNAU Agritech Portal]"
        "(https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs)"
    )

    st.warning(
        "Please verify current scheme benefits and eligibility "
        "with the Agriculture Department."
    )

    # Step 12: Keep older messages accessible without pushing down
    # the latest answer. Source expanders remain available.
    if len(st.session_state.messages) > 2:

        show_history = st.toggle(
            "Show previous conversation",
            value=False,
            key="show_chat_history"
        )

        if show_history:
            for message in st.session_state.messages[:-2]:
                display_message(message)
