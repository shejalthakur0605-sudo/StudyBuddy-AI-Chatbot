import math
import json
import hashlib
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env file
load_dotenv()

# Create Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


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


def retrieve(question, all_chunks, top_k=1):
    """
    Find the most relevant note chunks for a question.
    """

    question_vector = embed(question)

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

    # Sort by similarity score (highest first)
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]


def answer_from_notes(question, retrieved_chunks):
    """
    Generate an answer using only the retrieved notes.
    """

    context = "\n\n".join(
        f"Source: {item['source']}\n{item['text']}"
        for item in retrieved_chunks
    )

    prompt = f"""
    Answer the question using ONLY the study notes below.

    If the answer is not available in the notes,
    respond exactly: "not covered in my notes".

    Do not use outside knowledge.

    Study Notes:
    {context}

    Question: {question}

    Answer:
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


if __name__ == "__main__":

    # Load notes and embeddings
    all_chunks = load_notes()

    print("\nAll notes processed successfully!")
    print("Total chunks:", len(all_chunks))

    for i, item in enumerate(all_chunks):
        print(f"\nChunk {i + 1}")
        print("Source:", item["source"])
        print("Text:", item["text"][:100])
        print("Embedding length:", len(item["embedding"]))

    # Test cosine similarity
    vector_a = [1, 2, 3]
    vector_b = [1, 2, 3]

    score = cosine_similarity(vector_a, vector_b)

    print("\nCosine Similarity Test:")
    print("Similarity score:", score)

    # Test note retrieval
    question = "Who was the first person to walk on the moon?"

    results = retrieve(question, all_chunks)

    print("\nRetrieved Notes:")

    for result in results:
        print("\nSource:", result["source"])
        print("Similarity:", round(result["score"], 4))
        print("Text:", result["text"][:200])

        # Generate answer using retrieved notes
        answer = answer_from_notes(question, results)

        print("\nAnswer from Notes:")
        print(answer)


