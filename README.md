# StudyBuddy – AI Study Assistant & Chatbot

StudyBuddy is an AI-powered study assistant built using Python and Google's Gemini API. It helps college students understand academic topics through simple explanations, quizzes, summaries, and interactive conversations. It also allows students to upload personal study notes and ask questions based on their content using Retrieval-Augmented Generation (RAG).

## Features

### Week 1 – AI Chatbot
- Integrated Google Gemini API using Python.
- Built a terminal-based AI chatbot.
- Used `.env` to securely store the API key.
- Implemented basic API error handling.

### Week 2 – Conversation Memory
- Added conversation memory using a message history list.
- Created a reusable system prompt.
- Added prompt templates for different learning tasks.
- Implemented Explain, Quiz, and Summary commands.
- Added conversation history trimming to manage context length.

### Week 3 – Retrieval-Augmented Generation (RAG)
- Added personal study notes using `.txt` files.
- Implemented text chunking with overlapping words.
- Generated text embeddings using Gemini's embedding model.
- Implemented embedding caching to avoid repeated API calls.
- Calculated cosine similarity to find relevant notes.
- Retrieved the most relevant note chunks for a question.
- Generated answers using retrieved notes as context.
- Added a similarity threshold to reject unrelated questions.
- Added a `/notes` command to answer questions using personal notes.
- Returns "not covered in my notes" when information is unavailable.

### Week 4 – Streamlit UI, Evaluation and Guardrails
- Developed a web-based chatbot interface using Streamlit.
- Added support for uploading multiple TXT study notes.
- Integrated uploaded notes with the existing RAG pipeline.
- Maintained chat history using Streamlit session state.
- Implemented keyword-based guardrails for unrelated questions.
- Added an AI-generated response disclaimer.
- Implemented SHA-256 hashing for content-based file detection.
- Detects modified files even when their filenames remain unchanged.
- Removes outdated chunks and generates new embeddings when file content changes.
- Skips reprocessing when uploaded file content has not changed.
- Created an evaluation framework using `eval_questions.json` and `evaluate.py`.
- Successfully evaluated 8 test questions with 8 passing and 0 failing.

## Commands

| Command | Description |
|---|---|
| `/explain topic` | Explains a topic simply |
| `/quiz topic` | Generates 5 MCQs |
| `/summary topic` | Summarizes a topic |
| `/notes question` | Answers using personal study notes |
| `quit` | Exits the terminal chatbot |

You can also ask normal questions and follow-up questions.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- Streamlit
- python-dotenv
- JSON
- hashlib
- math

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
├── embeddings_cache.json
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/shejalthakur0605-sudo/StudyBuddy-AI-Chatbot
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

Create a `.env` file in the project folder and add your API key:

```text
GEMINI_API_KEY=your_api_key_here
```

### 6. Run the terminal chatbot

```bash
python main.py
```

### 7. Run the Streamlit application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal to access the StudyBuddy web interface.

## Adding Personal Study Notes

1. Open the StudyBuddy Streamlit application.
2. Go to the sidebar under **My Study Notes**.
3. Upload your study notes in `.txt` format.
4. Ask questions using the `/notes` command.

StudyBuddy processes uploaded notes by splitting them into chunks and generating embeddings.

### Content-Based File Change Detection

StudyBuddy uses SHA-256 hashing to identify changes in uploaded files.

- New files are processed and embedded.
- Unchanged files are skipped to avoid unnecessary processing.
- Modified files are detected even when their filenames remain the same.
- Previous chunks belonging to modified files are replaced with updated chunks and embeddings.

To update a note, save the changes on your computer, refresh the file uploader, and upload the updated file again.

## Testing

### Conversation Memory Test

Run:

```bash
python test_conversation.py
```

### Test RAG Functionality

Try an in-scope question:

```text
/notes What are the types of Machine Learning?
```

Try an out-of-scope question:

```text
/notes Who was the first person to walk on the moon?
```

The chatbot should respond with "not covered in my notes" when the information is unavailable in the notes.

### Run Evaluation

Run:

```bash
python evaluate.py
```

The evaluation framework:
- Loads test questions from `eval_questions.json`.
- Retrieves relevant information from study notes.
- Generates answers using the RAG pipeline.
- Checks answers against expected keywords.
- Displays PASS or FAIL results.

### Evaluation Results

| Metric | Result |
|---|---:|
| Total test cases | 8 |
| Passed | 8 |
| Failed | 0 |

All 8 evaluation test cases passed successfully.

## Security

- The Gemini API key is stored in `.env`.
- The `.env` file is excluded from Git using `.gitignore`.
- API keys should never be uploaded to GitHub or shared publicly.

## Known Limitations

- Currently supports TXT file uploads only.
- Uploaded notes and their embeddings are maintained within the active Streamlit session.
- Updated files must be uploaded again to reflect changes.
- Guardrails use basic keyword matching and may not detect every unrelated question.
- AI-generated responses may contain errors and should be verified.

## Future Improvements

- Add support for PDF document uploads.
- Improve guardrail detection.
- Add thumbs-up/thumbs-down feedback.
- Expand the evaluation dataset.
- Implement persistent storage for uploaded notes.
- Improve answer accuracy and retrieval quality.

---

**Developed as part of the Generative AI Internship – SkillMe.**