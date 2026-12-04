# StudyBuddy – AI Study Assistant & Chatbot

StudyBuddy is an AI-powered study assistant built using Python and Google's Gemini API. It helps college students understand academic topics through simple explanations, quizzes, summaries, and interactive conversations.

## Features

### Week 1
- Integrated Google Gemini API using Python.
- Built a terminal-based AI chatbot.
- Used `.env` to securely store the API key.
- Implemented basic API error handling.

### Week 2
- Added conversation memory using a message history list.
- Created a reusable system prompt.
- Added prompt templates for different learning tasks.
- Implemented Explain, Quiz, and Summary commands.
- Added conversation history trimming to manage context length.

## Commands

| Command | Description |
|---|---|
| `/explain topic` | Explains a topic simply |
| `/quiz topic` | Generates 5 MCQs |
| `/summary topic` | Summarizes a topic |
| `quit` | Exits the chatbot |

You can also ask normal questions and follow-up questions.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- python-dotenv

## Project Structure

```text
StudyBuddy-AI-Chatbot/
├── main.py
├── prompts.py
├── conversation.py
├── test_conversation.py
├── requirements.txt
├── .env
└── .gitignore
```

## Setup Instructions

1. Clone the repository:

```bash
git https://github.com/shejalthakur0605-sudo/StudyBuddy-AI-Chatbot
```

2. Open the project folder.

3. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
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

## Security

The Gemini API key is stored in `.env` and should never be uploaded to GitHub. The `.env` file is excluded using `.gitignore`.

## Learning Project

Developed as part of the SkillMe Generative AI Internship.

This project demonstrates learning and practical implementation of Large Language Model APIs, prompt engineering, conversation memory, and Python application development.