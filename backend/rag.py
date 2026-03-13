import os
from sentence_transformers import SentenceTransformer
import chromadb

# ----------------------------
# Embedding model
# ----------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")

# ----------------------------
# Persistent Vector DB
# ----------------------------

client = chromadb.PersistentClient(path="vector_db")

collection = client.get_or_create_collection(name="repo_code")

# ----------------------------
# Folders to ignore
# ----------------------------

IGNORE_DIRS = {
    "node_modules",
    ".git",
    ".next",
    "dist",
    "build",
    "__pycache__",
    ".venv",
    "venv",
    "vector_db"
}

# ----------------------------
# File extensions
# ----------------------------

CODE_EXTENSIONS = (
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".py",
    ".java",
    ".cpp",
    ".c",
    ".html",
    ".css",
    ".json",
    ".md"
)

# ----------------------------
# Chunk settings
# ----------------------------

CHUNK_LINES = 25      # lines per chunk
CHUNK_OVERLAP = 5    # overlapping lines


# ----------------------------
# Split file into chunks
# ----------------------------

def chunk_text(text):

    lines = text.split("\n")

    chunks = []

    start = 0

    while start < len(lines):

        end = start + CHUNK_LINES

        chunk = "\n".join(lines[start:end])

        if len(chunk.strip()) > 20:
            chunks.append(chunk)

        start += CHUNK_LINES - CHUNK_OVERLAP

    return chunks


# ----------------------------
# Should skip file
# ----------------------------

def should_skip(path):

    for ignore in IGNORE_DIRS:
        if ignore in path:
            return True

    return False


# ----------------------------
# INDEX REPOSITORY
# ----------------------------

def index_repo(repo_path):

    print("\n----- RAG INDEXING STARTED -----")

    indexed_chunks = 0

    for root, dirs, files in os.walk(repo_path):

        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for file in files:

            if not file.endswith(CODE_EXTENSIONS):
                continue

            path = os.path.join(root, file)

            if should_skip(path):
                continue

            try:

                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                chunks = chunk_text(content)

                for i, chunk in enumerate(chunks):

                    embedding = model.encode(chunk).tolist()

                    chunk_id = f"{path}_chunk_{i}"

                    collection.upsert(
                        embeddings=[embedding],
                        documents=[chunk],
                        metadatas=[{
                            "file": path,
                            "chunk": i
                        }],
                        ids=[chunk_id]
                    )

                    indexed_chunks += 1

                print(f"Indexed: {path} | chunks: {len(chunks)}")

            except Exception as e:

                print("Skipping:", path)

    print("Total chunks indexed:", indexed_chunks)

    print("----- RAG INDEXING COMPLETED -----\n")


# ----------------------------
# SEARCH RELEVANT FILE
# ----------------------------

def retrieve_file(issue, repo_path):

    print("\n----- RAG SEARCH -----")
    print("Query:", issue)

    # index repo if DB empty
    if collection.count() == 0:
        print("Vector DB empty → indexing repository")
        index_repo(repo_path)

    query_embedding = model.encode(issue).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5
    )

    if not results or not results.get("metadatas") or not results["metadatas"][0]:

        print("No relevant file found")
        return None

    files = []

    for meta in results["metadatas"][0]:

        file = meta["file"]

        if file not in files:
            files.append(file)

    print("\nTop matching files:")

    for f in files:
        print(" →", f)

    selected = files[0]

    print("\nSelected file:", selected)
    print("----------------------\n")

    return selected