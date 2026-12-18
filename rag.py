import time
from functools import lru_cache
import math
from dotenv import load_dotenv
import os
from google import genai

# Load API key from .env file
load_dotenv()

# Create Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

@lru_cache(maxsize=128)
def embed(text):
    """
    Convert text into a numerical vector using Gemini.
    """

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )

    return response.embeddings[0].values



def chunk_text(text, size=500, overlap=50):
    """
    Split text into overlapping word-based chunks.
    """

    if size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= size:
        raise ValueError("Overlap must be non-negative and smaller than size.")

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + size

        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        start += size - overlap

    return chunks


def cosine_similarity(a, b):
    """
    Calculate cosine similarity between two vectors.
    """

    dot_product = sum(x * y for x, y in zip(a, b))

    magnitude_a = math.sqrt(sum(x * x for x in a))
    magnitude_b = math.sqrt(sum(y * y for y in b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


def load_notes():
    """
    Load notes and reuse cached embeddings.
    """

    all_chunks = []
    cache_file = "embeddings_cache.json"

    # Load existing cache
    if os.path.exists(cache_file):
        with open(cache_file, "r", encoding="utf-8") as file:
            cache = json.load(file)
    else:
        cache = {}

    notes_folder = "notes"

    for filename in os.listdir(notes_folder):

        if filename.endswith(".txt"):

            file_path = os.path.join(notes_folder, filename)

            with open(file_path, "r", encoding="utf-8") as file:
                text = file.read()

            chunks = chunk_text(text)

            print(f"\nProcessing: {filename}")
            print("Chunks found:", len(chunks))

            for chunk in chunks:

                # Create a unique hash for each chunk
                chunk_hash = hashlib.sha256(
                    chunk.encode("utf-8")
                ).hexdigest()

                # Reuse embedding if already cached
                if chunk_hash in cache:
                    vector = cache[chunk_hash]["embedding"]
                    print("Using cached embedding")

                else:
                    vector = embed(chunk)
                    cache[chunk_hash] = {
                        "embedding": vector
                    }
                    print("Generated new embedding")

                all_chunks.append({
                    "text": chunk,
                    "embedding": vector,
                    "source": filename
                })

    # Save updated cache
    with open(cache_file, "w", encoding="utf-8") as file:
        json.dump(cache, file)

    return all_chunks



def retrieve(question, all_chunks, top_k=3):
    if not all_chunks:
        return []

    start = time.perf_counter()
    question_vector = embed(question)
    embedding_time = time.perf_counter() - start

    start = time.perf_counter()

    results = []

    for item in all_chunks:
        score = cosine_similarity(
            question_vector,
            item["embedding"]
        )

        results.append({
            "text": item["text"],
            "source": item["source"],
            "score": score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    retrieval_time = time.perf_counter() - start

    print(f"Question embedding: {embedding_time:.2f}s")
    print(f"Similarity search: {retrieval_time:.2f}s")

    return results[:top_k]




def answer_from_notes(question, retrieved_chunks):
    """
    Generate an accurate answer using retrieved study notes.
    """

    if not retrieved_chunks:
        return "not covered in my notes"

    context = "\n\n".join(
        f"Source: {item['source']}\n{item['text']}"
        for item in retrieved_chunks
    )

    prompt = f"""
You are StudyBuddy, a helpful AI study assistant.

Answer the student's question using the provided study notes.

Instructions:
1. Use the retrieved notes as your primary source.
2. Answer only what the notes support.
3. Explain concepts in simple and clear language.
4. Organize longer answers using bullet points when helpful.
5. You may provide simple illustrative real-life examples.
6. Clearly label examples as illustrative.
7. If the notes contain only partial information,
   explain what is available and mention what is missing.
8. Do not invent facts or unsupported information.
9. If the main concept is not covered in the notes,
   respond exactly: "not covered in my notes".

Study Notes:
{context}

Question: {question}

Answer:
"""

    start = time.perf_counter()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    generation_time = time.perf_counter() - start

    print(f"Answer generation: {generation_time:.2f}s")

    return response.text.strip() if response.text else (
        "Sorry, I couldn't generate an answer. Please try again."
    )


def is_academic_question(question):
    """
    Check whether a question is related to an academic subject.
    """

    prompt = f"""
    Classify the user's question.

    Return only one word:
    ACADEMIC - if it is related to education, learning,
    science, technology, programming, engineering,
    mathematics, or other academic subjects.

    NON_ACADEMIC - if it is about entertainment,
    weather, sports scores, shopping, personal recommendations,
    or unrelated everyday activities.

    Question: {question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip().upper()

    return result == "ACADEMIC"


