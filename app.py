
import hashlib
import streamlit as st

from supabase import create_client
from pypdf import PdfReader
from docx import Document

from main import ask_llm, SYSTEM_INSTRUCTION
from prompts import explain_concept, quiz_me, summarize_topic

from rag import (
    retrieve,
    answer_from_notes,
    chunk_text,
    embed,
    is_academic_question
)


# Page configuration
st.set_page_config(
    page_title="StudyBuddy",
    page_icon="📚",
    layout="centered"
)


# Connect to Supabase
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

if "access_token" in st.session_state:
    supabase.postgrest.auth(
        st.session_state.access_token
    )


# Extract text from uploaded files
def extract_text(uploaded_file):

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".txt"):
        return uploaded_file.getvalue().decode("utf-8")

    elif file_name.endswith(".pdf"):
        pdf = PdfReader(uploaded_file)

        text = ""

        for page in pdf.pages:
            text += page.extract_text() or ""

        return text

    elif file_name.endswith(".docx"):
        document = Document(uploaded_file)

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        return text

    return ""


# Student Authentication
st.title("StudyBuddy 📚")

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:

    auth_mode = st.radio(
        "Choose an option",
        ["Login", "Sign Up"],
        horizontal=True
    )

    email = st.text_input("Email address")

    password = st.text_input(
        "Password",
        type="password"
    )

    if auth_mode == "Sign Up":

        if st.button("Create Account"):

            try:
                supabase.auth.sign_up({
                    "email": email,
                    "password": password
                })

                st.success(
                    "Account created! Check your email for confirmation."
                )

            except Exception as e:
                st.error(f"Signup failed: {e}")

    else:

        if st.button("Login"):

            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                st.session_state.user = response.user
                st.session_state.access_token = (
                    response.session.access_token
                )

                st.success("Login successful!")
                st.rerun()

            except Exception as e:
                st.error(f"Login failed: {e}")

    st.stop()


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

if not isinstance(st.session_state.get("processed_files"), dict):
    st.session_state.processed_files = {}

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask me anything about your studies...")

if question:
    answer = None
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

# Load student notes and embeddings from Supabase
def get_notes():

    documents_response = (
        supabase.table("study_documents")
        .select("id, file_name")
        .execute()
    )

    documents = documents_response.data

    if not documents:
        return []

    document_names = {
        doc["id"]: doc["file_name"]
        for doc in documents
    }

    chunks_response = (
        supabase.table("document_chunks")
        .select("document_id, chunk_text, embedding")
        .execute()
    )

    all_chunks = []

    for chunk in chunks_response.data:

        document_id = chunk["document_id"]

        if document_id in document_names:

            all_chunks.append({
                "text": chunk["chunk_text"],
                "embedding": chunk["embedding"],
                "source": document_names[document_id]
            })

    return all_chunks


# Rewrite follow-up questions
def get_contextual_question(question, chat_history):

    history = ""

    for message in chat_history[-6:]:
        history += (
            f"{message['role']}: {message['content']}\n"
        )

    prompt = f"""
    You are a question rewriter for a study assistant.

    Use the conversation history to understand the student's
    latest question.

    Rewrite the latest question as a complete, standalone
    academic question.

    Do not answer the question.
    Do not add new topics.
    If the question is already complete, keep its meaning.

    Conversation history:
    {history}

    Latest question: {question}

    Rewritten question:
    """

    response = ask_llm([
        {
            "role": "system",
            "content": "Rewrite follow-up questions clearly."
        },
        {
            "role": "user",
            "content": prompt
        }
    ])

    return response.strip() if response else question


# Save uploaded notes and embeddings to Supabase
def save_notes_to_supabase(filename, file_hash, file_type, text, chunks):

    user_id = st.session_state.user.id

    # Check whether this student already has this file
    existing = (
        supabase.table("study_documents")
        .select("id, file_hash")
        .eq("user_id", user_id)
        .eq("file_name", filename)
        .execute()
    )

    # Reuse existing document if its content is unchanged
    for document in existing.data:

        if document["file_hash"] == file_hash:
            return False

    # Check for identical content under another filename
    same_content = (
        supabase.table("study_documents")
        .select("id")
        .eq("user_id", user_id)
        .eq("file_hash", file_hash)
        .execute()
    )

    if same_content.data:
        return False

    # Delete previous version if the file was modified
    for document in existing.data:

        supabase.table("study_documents").delete().eq(
            "id", document["id"]
        ).execute()

    # Save new document information
    document_response = (
        supabase.table("study_documents")
        .insert({
            "user_id": user_id,
            "file_name": filename,
            "file_hash": file_hash,
            "file_type": file_type,
            "extracted_text": text
        })
        .execute()
    )

    document_id = document_response.data[0]["id"]

    # Generate embeddings for new chunks
    chunk_records = []

    for index, chunk in enumerate(chunks):

        chunk_records.append({
            "document_id": document_id,
            "chunk_text": chunk,
            "embedding": embed(chunk),
            "chunk_index": index
        })

    # Save chunks to Supabase
    if chunk_records:

        supabase.table("document_chunks").insert(
            chunk_records
        ).execute()

    return True


# Sidebar: Upload personal notes
st.sidebar.header("📂 My Study Notes")

if "uploader_version" not in st.session_state:
    st.session_state.uploader_version = 0

if st.sidebar.button("🔄 Refresh file uploader"):

    st.session_state.uploader_version += 1
    st.rerun()

uploaded_files = st.sidebar.file_uploader(
    "Upload your study notes",
    type=["txt", "pdf", "docx"],
    accept_multiple_files=True,
    key=f"uploader_{st.session_state.uploader_version}"
)



# Process uploaded files
if uploaded_files:

    for uploaded_file in uploaded_files:

        file_content = uploaded_file.getvalue()

        # Generate SHA-256 hash
        file_hash = hashlib.sha256(
            file_content
        ).hexdigest()

        old_hash = st.session_state.processed_files.get(
            uploaded_file.name
        )

        # Process new or modified files
        if old_hash != file_hash:

            try:

                # Extract text
                text = extract_text(uploaded_file)

                if not text.strip():

                    st.sidebar.warning(
                        f"No readable text found in {uploaded_file.name}. "
                        "If this is a scanned PDF, OCR is required."
                    )

                    continue

                # Split text into chunks
                chunks = chunk_text(text)

                if not chunks:

                    st.sidebar.warning(
                        f"No text chunks created for {uploaded_file.name}."
                    )

                    continue

                # Save document and embeddings
                saved = save_notes_to_supabase(
                    filename=uploaded_file.name,
                    file_hash=file_hash,
                    file_type=uploaded_file.name.split(".")[-1].lower(),
                    text=text,
                    chunks=chunks
                )

                # Store updated hash
                st.session_state.processed_files[
                    uploaded_file.name
                ] = file_hash

                if saved:

                    st.sidebar.success(
                        f"Processed successfully: {uploaded_file.name}"
                    )

                else:

                    st.sidebar.info(
                        f"Already saved: {uploaded_file.name}. "
                        "No new embeddings generated."
                    )

            except Exception as error:

                st.sidebar.error(
                    f"Could not process {uploaded_file.name}: {error}"
                )

        else:

            st.sidebar.info(
                f"No changes detected: {uploaded_file.name}"
            )



# Reload all saved notes from Supabase
try:
    all_chunks = get_notes()

except Exception as error:
    all_chunks = []
    st.error(f"Could not reload notes: {error}")


# Generate answer only when a question is submitted
if question:

    answer = None

    # Show thinking indicator
    with st.chat_message("assistant"):

        with st.spinner("StudyBuddy is thinking..."):

            question_text = question.strip()
            lower_question = question_text.lower()

            # Handle study commands directly
            if lower_question.startswith("/explain"):
                topic = question_text[len("/explain"):].strip()
                prompt = explain_concept(topic) if topic else None

            elif lower_question.startswith("/quiz"):
                topic = question_text[len("/quiz"):].strip()
                prompt = quiz_me(topic) if topic else None

            elif lower_question.startswith("/summary"):
                topic = question_text[len("/summary"):].strip()
                prompt = summarize_topic(topic) if topic else None

            else:
                prompt = None

            if lower_question.startswith(("/explain", "/quiz", "/summary")):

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
                            answer = "Sorry, I couldn't generate a response. Please try again."

                    except Exception as error:
                        answer = f"Something went wrong: {error}"

            else:
                # Automatically use RAG for normal questions
                # and retain /notes for backward compatibility

                if lower_question.startswith("/notes"):
                    notes_question = question_text[len("/notes"):].strip()
                    explicit_notes = True
                else:
                    notes_question = question_text
                    explicit_notes = False

                if not notes_question:
                    answer = "Please enter a question."

                elif not all_chunks:
                    if explicit_notes:
                        answer = "No study notes are available. Please upload some notes."
                    else:
                        try:
                            is_academic = is_academic_question(notes_question)

                            if is_academic is False:
                                answer = (
                                    "Sorry, I can only help with academic questions "
                                    "related to learning, education, science, technology, "
                                    "and other study subjects."
                                )
                            elif is_academic is None:
                                answer = "Sorry, I couldn't check your question. Please try again."
                            else:
                                st.session_state.llm_history.append({
                                    "role": "user",
                                    "content": notes_question
                                })

                                answer = ask_llm(st.session_state.llm_history)

                                if answer:
                                    st.session_state.llm_history.append({
                                        "role": "assistant",
                                        "content": answer
                                    })
                                else:
                                    answer = "Sorry, I couldn't generate a response. Please try again."

                        except Exception as error:
                            answer = f"Something went wrong: {error}"

                else:
                    try:
                        results = retrieve(
                            notes_question,
                            all_chunks,
                            top_k=3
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

        # Display final answer
        st.markdown(answer or "Sorry, I couldn't generate a response.")

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer or "Sorry, I couldn't generate a response."
    })

