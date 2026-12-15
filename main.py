
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from conversation import Conversation
from prompts import explain_concept, quiz_me, summarize_topic
from rag import load_notes, retrieve, answer_from_notes

import time

# Load API key from .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
print("API key loaded:", bool(api_key))

# Check API key
if not api_key:
    print("Error: Gemini API key not found. Check your .env file.")
    raise SystemExit(1)

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Instruction for StudyBuddy
SYSTEM_INSTRUCTION = """
You are a helpful study assistant for a college student.
Explain concepts in simple language.
Give clear and easy-to-understand answers.
"""


# Function to ask questions to Gemini
def ask_llm(messages):
    try:
        # Get the system prompt separately
        system_prompt = next(
            message["content"]
            for message in messages
            if message["role"] == "system"
        )

        # Convert conversation history into Gemini format
        chat_history = []

        for message in messages:

            if message["role"] == "system":
                continue

            role = message["role"]

            if role == "assistant":
                role = "model"

            chat_history.append({
                "role": role,
                "parts": [{"text": message["content"]}]
            })

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=chat_history,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                max_output_tokens=1000,
                temperature=0.5
            )
        )

        return response.text

    except Exception as error:
        print("Gemini API error:", error)
        return None


if __name__ == "__main__":

    conversation = Conversation()

    # Load personal notes and embeddings
    all_chunks = load_notes()

    print("\nWelcome to StudyBuddy!")
    print("Your AI Study Assistant")
    print("Commands:")
    print("/explain <topic> - Explain a topic")
    print("/quiz <topic> - Generate a quiz")
    print("/summary <topic> - Summarize a topic")
    print("/notes <question> - Answer using your personal notes")
    print("Type 'quit' to exit.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() == "quit":
            print("StudyBuddy: Goodbye! Happy learning!")
            break

        if not question:
            print("Please enter a question.")
            continue

        # Week 3: Answer using personal notes
        if question.startswith("/notes"):

            notes_question = question[len("/notes"):].strip()

            if not notes_question:
                print("Please enter a question after /notes.")
                continue

            # Retrieve the most relevant note
            results = retrieve(notes_question, all_chunks, top_k=1)

            if not results:
                print("StudyBuddy: not covered in my notes")
                continue

            # Display similarity score
            print("Similarity score:", round(results[0]["score"], 4))
            
            if results[0]["score"] < 0.5:
                    print("StudyBuddy: not covered in my notes")
                    print()
                    continue

            # Generate answer using retrieved notes
            answer = answer_from_notes(notes_question, results)

            print("\nStudyBuddy:", answer)
            print()
            continue

        # Week 1 and Week 2: Handle prompt template commands
        if question.startswith("/explain "):
            topic = question.split(" ", 1)[1].strip()
            prompt = explain_concept(topic)

        elif question.startswith("/quiz "):
            topic = question.split(" ", 1)[1].strip()
            prompt = quiz_me(topic)

        elif question.startswith("/summary "):
            topic = question.split(" ", 1)[1].strip()
            prompt = summarize_topic(topic)

        else:
            prompt = question

        # Check whether a command has a topic
        if question.startswith(("/explain", "/quiz", "/summary")) and not topic:
            print("Please enter a topic after the command.")
            continue

        # Save user's question or generated prompt
        conversation.add_message("user", prompt)

        # Send conversation history to Gemini
        answer = ask_llm(conversation.get_messages())

        if answer:
            conversation.add_message("assistant", answer)

            print("\nStudyBuddy:", answer)
            print()
