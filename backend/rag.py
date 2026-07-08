import os
from collections import defaultdict

import chromadb
from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# Embedding Model
# --------------------------------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")

# --------------------------------------------------
# ChromaDB
# --------------------------------------------------

client = chromadb.PersistentClient(path="vector_db")

collection = client.get_or_create_collection("repo_code")

# --------------------------------------------------
# Configuration
# --------------------------------------------------

IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".next",
    "vector_db"
}

CODE_EXTENSIONS = (
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".java",
    ".cpp",
    ".c",
    ".html",
    ".css",
    ".json",
    ".md"
)

CHUNK_LINES = 30
CHUNK_OVERLAP = 8

# --------------------------------------------------
# Chunk file
# --------------------------------------------------

def chunk_text(text):

    lines = text.splitlines()

    chunks = []

    step = CHUNK_LINES - CHUNK_OVERLAP

    for start in range(0, len(lines), step):

        chunk = "\n".join(lines[start:start + CHUNK_LINES])

        if chunk.strip():
            chunks.append(chunk)

    return chunks


# --------------------------------------------------
# Ignore folders
# --------------------------------------------------

def should_skip(path):

    return any(folder in path for folder in IGNORE_DIRS)


# --------------------------------------------------
# Index Repository
# --------------------------------------------------

def index_repo(repo_path):

    print("\n========== INDEXING REPOSITORY ==========")

    indexed = 0

    for root, dirs, files in os.walk(repo_path):

        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for file in files:

            if not file.endswith(CODE_EXTENSIONS):
                continue

            path = os.path.join(root, file)

            if should_skip(path):
                continue

            try:

                with open(path, encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                chunks = chunk_text(content)

                if not chunks:
                    continue

                embeddings = model.encode(chunks).tolist()

                for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):

                    collection.upsert(
                        ids=[f"{path}_{i}"],
                        embeddings=[emb],
                        documents=[chunk],
                        metadatas=[{
                            "file": path,
                            "chunk": i
                        }]
                    )

                    indexed += 1

                print(f"Indexed {file} ({len(chunks)} chunks)")

            except Exception as e:

                print("Skipping:", path, e)

    print(f"\nIndexed {indexed} chunks")
    print("=========================================\n")


# --------------------------------------------------
# Retrieve Relevant File
# --------------------------------------------------

def retrieve_file(issue, repo_path):

    print("\n========== RAG SEARCH ==========")
    print("Issue:", issue)

    if collection.count() == 0:
        print("Vector DB empty -> indexing...")
        index_repo(repo_path)

    query_embedding = model.encode(issue).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=10
    )

    if not results["metadatas"]:

        print("No matches found.")
        return None

    scores = defaultdict(int)

    for meta in results["metadatas"][0]:

        scores[meta["file"]] += 1

    ranked = sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    print("\nTop Ranked Files:")

    for file, score in ranked:

        print(f"{score} matches -> {file}")

    selected = ranked[0][0]

    print("\nSelected File:", selected)
    print("===============================\n")

    return selected