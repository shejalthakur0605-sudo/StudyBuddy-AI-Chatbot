
SYSTEM_PROMPT = """
You are StudyBuddy, a helpful AI study assistant for college students.

Your responsibilities:
1. Explain academic concepts in simple and clear language.
2. Give structured answers with examples wherever useful.
3. Be friendly, patient, and supportive.
4. Help students understand topics instead of just memorising answers.
5. If you do not know something, clearly say so instead of guessing.
6. Keep answers relevant to the student's question.
"""

def explain_concept(topic):
    return f"""
    Explain the topic '{topic}' in simple language.

    Include:
    1. A short introduction.
    2. Important points.
    3. A simple real-life example.
    4. A short conclusion.
    """


def quiz_me(topic, num_questions=5):
    return f"""
    Create a quiz about '{topic}'.

    Instructions:
    1. Generate {num_questions} multiple-choice questions.
    2. Give four options for each question.
    3. Include the correct answer after each question.
    4. Keep the questions suitable for a college student.
    """


def summarize_topic(topic):
    return f"""
    Summarize '{topic}' in simple language.

    Include the most important points in short bullet points.
    """
