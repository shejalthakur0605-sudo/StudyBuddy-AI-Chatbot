# StudyBuddy – AI Study Assistant & Chatbot

StudyBuddy is an AI-powered study assistant built using Python and Google's Gemini API. It helps college students understand academic topics through simple explanations, quizzes, summaries, and interactive conversations.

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

## Commands

| Command | Description |
|---|---|
| `/explain topic` | Explains a topic simply |
| `/quiz topic` | Generates 5 MCQs |
| `/summary topic` | Summarizes a topic |
| `/notes question` | Answers using personal study notes |
| `quit` | Exits the chatbot |

You can also ask normal questions and follow-up questions.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- python-dotenv
- JSON
- hashlib
- math

## Project Structure

```text
StudyBuddy-AI-Chatbot/
├── main.py
├── prompts.py
├── conversation.py
├── test_conversation.py
├── rag.py
├── notes/
│   ├── artificial_intelligence.txt
│   ├── machine_learning.txt
│   └── cloud_computing.txt
├── embeddings_cache.json
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Setup Instructions

1. Clone the repository:

```bash
git clone https://github.com/shejalthakur0605-sudo/StudyBuddy-AI-Chatbot
```

2. Open the project folder:

```bash
cd StudyBuddy-AI-Chatbot
```

3. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

4. Install the dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file in the project folder and add your Gemini API key:

```text
GEMINI_API_KEY=your_api_key_here
```

6. Run the chatbot:

```bash
python main.py
```

## Testing

Run the conversation memory test:

```bash
python test_conversation.py
```

Test the RAG functionality using:

```text
/notes What are the types of Machine Learning?
```

Test an out-of-scope question:

```text
/notes Who was the first person to walk on the moon?
```

The chatbot should respond with "not covered in my notes" when the information is not available in your notes.

## Security

The Gemini API key is stored in `.env` and should