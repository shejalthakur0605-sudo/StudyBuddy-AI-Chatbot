# StudyBuddy – AI Study Assistant & Chatbot

## Project Overview
StudyBuddy is a terminal-based AI study assistant built using Python and Google's Gemini API. It helps students understand academic concepts by providing simple and easy-to-understand answers.

## Features
- Answers academic questions using an LLM.
- Provides simple explanations.
- Supports multiple questions in one session.
- Allows users to exit by typing `quit`.
- Handles API errors.
- Uses environment variables to protect the API key.

## Technologies Used
- Python
- Google Gemini API
- Google Gen AI SDK
- python-dotenv

## Project Structure
```text
StudyBuddy-AI-Chatbot/
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Setup Instructions

1. Clone this repository:
   `git clone YOUR_GITHUB_REPOSITORY_LINK`

2. Open the project folder.

3. Install the required packages:
   `pip install -r requirements.txt`

4. Create a `.env` file in the project folder and add your Gemini API key:
   `GEMINI_API_KEY=your_api_key_here`

5. Run the chatbot:
   `python main.py`

## Usage
- Enter your academic question.
- StudyBuddy generates an AI-powered answer.
- Type `quit` to exit the chatbot.

## Security
The API key is stored in a `.env` file and is excluded from Git using `.gitignore`. Never upload your actual API key to GitHub.

## Learning Outcome
This project helped me understand how to connect a Python application with a Large Language Model (LLM) using an API, manage API keys securely, and build a basic AI-powered chatbot.