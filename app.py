
import hashlib
import streamlit as st

from main import ask_llm, SYSTEM_INSTRUCTION
from prompts import explain_concept, quiz_me, summarize_topic
from rag import load_notes, retrieve, answer_from_notes, chunk_text, embed


# Page configuration
st.set_page_config(
    page_title="StudyBuddy",
    page_icon="📚",
    layout="centered"
)


# Load existing notes and embeddings once
@st.cache_resource
def get_notes():
    return load_notes()


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "llm_history" not in st.session_state:
    st.session_state.llm_history = [
        {
            "role": "system",
            "content": SYSTEM_INSTRUCTION
        }
    ]

if "uploaded_chunks" not in st.session_state:
    st.session_state.uploaded_chunks = []

if not isinstance(st.session_state.get("processed_files"), dict):
    st.session_state.processed_files = {}


# App title
st.title("📚 StudyBuddy")
st.write("Your AI-powered study assistant")

# AI disclaimer
st.info(
    "Note: Responses are AI-generated and may contain errors. "
    "Please verify important information."
)


# Sidebar: Upload personal notes
st.sidebar.header("📂 My Study Notes")

if "uploader_version" not in st.session_state:
    st.session_state.uploader_version = 0

if st.sidebar.button("🔄 Refresh file uploader"):
    st.session_state.uploader_version += 1
    st.rerun()

uploaded_files = st.sidebar.file_uploader(
    "Upload your study notes (.txt)",
    type=["txt"],
    accept_multiple_files=True,
    key=f"notes_uploader_{st.session_state.uploader_version}"
)


# Load existing notes
try:
    all_chunks = get_notes()
except Exception as error:
    all_chunks = []
    st.error(f"Could not load notes: {error}")


# Process uploaded notes using content-based file detection
if uploaded_files:

    for uploaded_file in uploaded_files:

        file_content = uploaded_file.getvalue()

        # Generate SHA-256 hash
        file_hash = hashlib.sha256(file_content).hexdigest()

        old_hash = st.session_state.processed_files.get(
            uploaded_file.name
        )

        # Process new or modified files
        if old_hash != file_hash:

            try:
                text = file_content.decode("utf-8")
                chunks = chunk_text(text)

                # Remove old chunks for this file
                st.session_state.uploaded_chunks = [
                    chunk for chunk in st.session_state.uploaded_chunks
                    if chunk["source"] != uploaded_file.name
                ]

                # Generate new embeddings
                for chunk in chunks:
                    st.session_state.uploaded_chunks.append({
                        "text": chunk,
                        "embedding": embed(chunk),
                        "source": uploaded_file.name
                    })

                # Store updated hash
                st.session_state.processed_files[
                    uploaded_file.name
                ] = file_hash

                st.sidebar.success(
                    f"Updated successfully: {uploaded_file.name}"
                )

            except Exception as error:
                st.sidebar.error(
                    f"Could not process {uploaded_file.name}: {error}"
                )

        else:
            st.sidebar.info(
                f"No changes detected: {uploaded_file.name}"
            )


# Combine existing and uploaded notes
all_chunks = all_chunks + st.session_state.uploaded_chunks


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
if question := st.chat_input("Ask me anything about your studies..."):

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    answer = None

    # Basic guardrail for unrelated questions
    off_topic_keywords = [
    "weather",
    "cricket score",
    "football score",
    "movie recommendation",
    "recommend a movie",
    "recommend me a movie",
    "celebrity gossip",
    "stock price"
]

    if any(keyword in question.lower() for keyword in off_topic_keywords):

        answer = (
            "Sorry, I can only answer questions based on your uploaded "
            "study notes. This topic is not covered in the available notes."
        )

    # Handle /notes command using RAG
    elif question.startswith("/notes"):

        notes_question = question[len("/notes"):].strip()

        if not notes_question:
            answer = "Please enter a question after /notes."

        elif not all_chunks:
            answer = "No study notes are available. Please upload some notes."

        else:
            try:
                results = retrieve(
                    notes_question,
                    all_chunks,
                    top_k=1
                )

                if not results or results[0]["score"] < 0.5:
                    answer = "not covered in my notes"

                else:
                    answer = answer_from_notes(
                        notes_question,
                        results
                    )

            except Exception as error:
                answer = f"Unable to retrieve notes: {error}"

    # Handle normal questions and other commands
    else:

        if question.startswith("/explain"):
            topic = question[len("/explain"):].strip()
            prompt = explain_concept(topic) if topic else None

        elif question.startswith("/quiz"):
            topic = question[len("/quiz"):].strip()
            prompt = quiz_me(topic) if topic else None

        elif question.startswith("/summary"):
            topic = question[len("/summary"):].strip()
            prompt = summarize_topic(topic) if topic else None

        else:
            prompt = question

        if prompt is None:
            answer = "Please enter a topic after the command."

        else:
            try:
                st.session_state.llm_history.append({
                    "role": "user",
                    "content": prompt
                })

                answer = ask_llm(
                    st.session_state.llm_history
                )

                if answer:
                    st.session_state.llm_history.append({
                        "role": "assistant",
                        "content": answer
                    })
                else:
                    answer = (
                        "Sorry, I couldn't generate a response. "
                        "Please try again."
                    )

            except Exception as error:
                answer = f"Something went wrong: {error}"

    # Display assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    with st.chat_message("assistant"):
        st.markdown(answer)
