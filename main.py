
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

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

import time

def ask_llm(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                max_output_tokens=300,
                temperature=0.5
            )
        )
        return response.text

    except Exception as error:
        print("Gemini API error:", error)
        return None
    
# Run the StudyBuddy chatbot
if __name__ == "__main__":

    print("\nWelcome to StudyBuddy!")
    print("Your AI Study Assistant")
    print("Type 'quit' to exit.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() == "quit":
            print("StudyBuddy: Goodbye! Happy learning!")
            break

        if not question:
            print("Please enter a question.")
            continue

        answer = ask_llm(question)

        if answer:
            print("\nStudyBuddy:", answer)
            print()