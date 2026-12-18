# StudyBuddy – AI Study Assistant & Chatbot

StudyBuddy is an AI-powered study assistant built using Python, Google's Gemini API, and Streamlit. It helps college students understand academic topics through simple explanations, quizzes, summaries, and interactive conversations.

It also allows students to upload personal study documents and ask questions based on their content using Retrieval-Augmented Generation (RAG). Supabase provides user authentication and persistent storage for uploaded documents and their embeddings.

## Features

### Week 1 – AI Chatbot
- Integrated Google Gemini API using Python.
- Built a terminal-based AI chatbot.
- Used `.env` to securely store the API key.
- Implemented basic API error handling.

### Week 2 – Conversation Memory
- Added conversation memory using message history.
- Created reusable system prompts.
- Added prompt templates for different learning tasks.
- Implemented Explain, Quiz, and Summary commands.
- Added conversation history management.

### Week 3 – Retrieval-Augmented Generation (RAG)
- Implemented text chunking with overlapping words.
- Generated text embeddings using Gemini's embedding model.
- Implemented cosine similarity for semantic retrieval.
- Retrieved relevant document chunks for user questions.
- Generated answers using retrieved notes as context.
- Added a similarity threshold to reject unrelated questions.
- Added a `/notes` command for question answering using personal notes.
- Returns `not covered in my notes` when the information is unavailable.

### Week 4 – Streamlit UI, Supabase Integration and Guardrails
- Developed a web-based chatbot interface using Streamlit.
- Added support for TXT, PDF, and DOCX document uploads.
- Integrated Supabase authentication for user accounts.
- Stored uploaded documents and embeddings in Supabase.
- Implemented persistent storage for study documents.
- Used Row Level Security (RLS) to protect user-specific data.
- Implemented SHA-256 hashing for file change detection.
- Detects modified files even when filenames remain unchanged.
- Skips reprocessing of unchanged files, including across application sessions.
- Replaces outdated document chunks and embeddings when files are modified.
- Maintained chat history using Streamlit session state.
- Implemented academic-question guardrails.
- Added an AI-generated response disclaimer.
- Added loading feedback while generating responses.

## Commands

| Command | Description |
|---|---|
| `/explain topic` | Explains a topic in simple language |
| `/quiz topic` | Generates 5 multiple-choice questions |
| `/summary topic` | Summarizes a topic |
| `/notes question` | Answers questions using uploaded study notes |
| `quit` | Exits the terminal chatbot |

You can also ask normal questions and follow-up questions.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- Streamlit
- Supabase
- PostgreSQL
- RAG
- Embeddings and cosine similarity
- SHA-256 hashing
- python-dotenv
- pypdf
- python-docx

## Project Structure

```text
StudyBuddy-AI-Chatbot/
│
├── app.py
├── main.py
├── prompts.py
├── conversation.py
├── test_conversation.py
├── rag.py
├── evaluate.py
├── eval_questions.json
│
├── notes/
│   ├── artificial_intelligence.txt
│   ├── machine_learning.txt
│   ├── cloud_computing.txt
│   └── cybersecurity.txt
│
├── requirements.txt
├── .env
├── .gitignore
├── .streamlit/
│   └── secrets.toml
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/shejalthakur0605-sudo/StudyBuddy-AI-Chatbot.git
```

### 2. Open the project folder

```bash
cd StudyBuddy-AI-Chatbot
```

### 3. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project folder:

```text
GEMINI_API_KEY=your_api_key_here
```

### 6. Configure Supabase

- Create a Supabase project.
- Set up the required `study_documents` and `document_chunks` tables.
- Configure the authentication and Row Level Security policies.
- Add your Supabase project URL and publishable key to `.streamlit/secrets.toml`.

Example configuration:

```toml
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_publishable_key"
```

### 7. Run the terminal chatbot

```bash
python main.py
```

### 8. Run the Streamlit application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal to access StudyBuddy.

## Adding Personal Study Notes

1. Log in to the StudyBuddy application.
2. Open the sidebar under **My Study Notes**.
3. Upload your TXT, PDF, or DOCX study documents.
4. Ask questions using the `/notes` command.

StudyBuddy extracts document text, divides it into overlapping chunks, generates embeddings, and stores the documents and chunks in Supabase.

## Content-Based File Change Detection

StudyBuddy uses SHA-256 hashing to identify changes in uploaded files.

- New documents are processed and stored.
- Unchanged documents are not processed again.
- Duplicate uploads are detected across application sessions.
- Modified files are detected even when their filenames remain unchanged.
- Previous chunks belonging to modified files are replaced with updated chunks and embeddings.

## Testing

### Conversation Memory Test

```bash
python test_conversation.py
```

### Test RAG Functionality

Try a question covered by your uploaded notes:

```text
/notes What are the types of Machine Learning?
```

Try a question that is not covered:

```text
/notes Explain quantum computing.
```

StudyBuddy should respond with `not covered in my notes` when the requested information is unavailable.

## Security

- Gemini API credentials are stored in `.env`.
- Supabase credentials are stored in Streamlit secrets.
- `.env` and `secrets.toml` are excluded from Git using `.gitignore`.
- Supabase Row Level Security restricts access to user-specific documents and chunks.
- API keys and credentials should never be uploaded to GitHub or shared publicly.

## Known Limitations

- AI-generated answers may occasionally contain inaccurate information.
- Guardrails may not identify every unrelated question.
- Retrieval quality depends on document content and similarity scores.
- Large document collections may require database pagination and retrieval optimization.
- Authentication session refresh and persistence can be improved.

## Future Improvements

- Implement streaming responses.
- Improve semantic retrieval and answer evaluation.
- Expand the automated evaluation dataset.
- Add user feedback for generated answers.
- Optimize retrieval for large document collections.
- Improve authentication session management.

---

**Developed as part of the Generative AI Internship – SkillMe.**