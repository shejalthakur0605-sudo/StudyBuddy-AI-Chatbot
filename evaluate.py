import json
from rag import load_notes, retrieve, answer_from_notes

# Load evaluation questions
with open("eval_questions.json", "r", encoding="utf-8") as file:
    questions = json.load(file)

# Load study notes
all_chunks = load_notes()

passed = 0
failed = 0

print("\nStudyBuddy Evaluation Results")
print("-" * 35)

for item in questions:

    question = item["question"]
    expected_keyword = item["expected_keyword"].lower()

    results = retrieve(question, all_chunks, top_k=1)

    if not results or results[0]["score"] < 0.5:
        answer = "not covered in my notes"
    else:
        answer = answer_from_notes(question, results)

    if expected_keyword in answer.lower():
        print(f"PASS: {question}")
        passed += 1
    else:
        print(f"FAIL: {question}")
        print(f"Expected keyword: {expected_keyword}")
        print(f"Answer: {answer}")

        failed += 1

print("\nEvaluation Summary")
print("-" * 35)
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total: {len(questions)}")
