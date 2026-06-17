"""
embedder.py — RepoLens
Chunks code files and stores embeddings in ChromaDB (or a pure-Python in-memory fallback if ChromaDB is unavailable).
"""

import os
import hashlib
from typing import List, Dict

# Try to import chromadb, but fail gracefully
try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

# Max characters per chunk (roughly 300-400 tokens)
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200

def chunk_file(path: str, content: str) -> List[Dict]:
    """
    Split a file's content into overlapping chunks.
    Each chunk knows which file it came from.
    """
    chunks = []
    start = 0
    chunk_index = 0

    while start < len(content):
        end = start + CHUNK_SIZE
        chunk_text = content[start:end]

        chunks.append({
            "id": f"{path}::chunk{chunk_index}",
            "text": chunk_text,
            "metadata": {
                "path": path,
                "chunk_index": chunk_index,
                "start_char": start,
            }
        })

        chunk_index += 1
        start += CHUNK_SIZE - CHUNK_OVERLAP  # overlap for context continuity

    return chunks

def get_repo_id(repo_url: str) -> str:
    """Create a safe collection/repo identifier from a repo URL."""
    return "repo_" + hashlib.md5(repo_url.encode()).hexdigest()[:12]


class InMemoryEmbedder:
    """A pure-Python in-memory fallback vector database using OpenAI Embeddings."""
    def __init__(self):
        print("[Embedder] ChromaDB unavailable or failed. Using pure-Python InMemoryEmbedder fallback!")
        from openai import OpenAI
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Map: repo_id -> list of chunks, where each chunk has {id, text, metadata, embedding}
        self.repos = {}

    def get_embedding(self, text: str) -> List[float]:
        try:
            response = self.client.embeddings.create(
                input=[text.replace("\n", " ")],
                model="text-embedding-3-small"
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"[InMemoryEmbedder] Failed to get embedding: {e}")
            # Fallback to zero vector if API fails (so the app doesn't crash)
            return [0.0] * 1536

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        try:
            # Batch calls to OpenAI to be fast and cheap
            cleaned_texts = [t.replace("\n", " ") for t in texts]
            response = self.client.embeddings.create(
                input=cleaned_texts,
                model="text-embedding-3-small"
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"[InMemoryEmbedder] Failed batch embedding: {e}")
            return [[0.0] * 1536 for _ in texts]

    def index_repo(self, repo_url: str, files: List[Dict]) -> int:
        repo_id = get_repo_id(repo_url)
        all_chunks = []
        for f in files:
            chunks = chunk_file(f["path"], f["content"])
            all_chunks.extend(chunks)

        if not all_chunks:
            return 0

        print(f"[InMemoryEmbedder] Embedding {len(all_chunks)} chunks for {repo_url}...")
        texts = [c["text"] for c in all_chunks]
        
        # Embed in batches of 100 to avoid limits
        embeddings = []
        batch_size = 100
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            embeddings.extend(self.get_embeddings_batch(batch))

        for chunk, emb in zip(all_chunks, embeddings):
            chunk["embedding"] = emb

        self.repos[repo_id] = all_chunks
        print(f"[InMemoryEmbedder] Indexed {len(all_chunks)} chunks successfully.")
        return len(all_chunks)

    def search(self, repo_url: str, question: str, top_k: int = 5) -> List[Dict]:
        repo_id = get_repo_id(repo_url)
        chunks = self.repos.get(repo_id, [])
        if not chunks:
            return []

        # Get embedding of the question
        query_emb = self.get_embedding(question)

        # Compute dot product (cosine similarity since embeddings are normalized)
        scored_chunks = []
        for c in chunks:
            emb = c.get("embedding", [])
            if not emb or len(emb) != len(query_emb):
                score = 0.0
            else:
                score = sum(x * y for x, y in zip(query_emb, emb))
            scored_chunks.append((score, c))

        # Sort descending by score
        scored_chunks.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, c in scored_chunks[:top_k]:
            results.append({
                "text": c["text"],
                "path": c["metadata"]["path"],
                "distance": float(1.0 - score)  # simulate distance
            })
        return results

    def has_repo(self, repo_url: str) -> bool:
        repo_id = get_repo_id(repo_url)
        return repo_id in self.repos and len(self.repos[repo_id]) > 0


class RepoEmbedder:
    def __init__(self):
        self.use_fallback = not CHROMADB_AVAILABLE
        self.underlying = None

        if not self.use_fallback:
            try:
                # Persistent local ChromaDB
                self.client = chromadb.Client()
                self.embed_fn = embedding_functions.OpenAIEmbeddingFunction(
                    api_key=os.getenv("OPENAI_API_KEY"),
                    model_name="text-embedding-3-small"
                )
                print("[Embedder] ChromaDB initialized successfully.")
            except Exception as e:
                print(f"[Embedder] ChromaDB init failed: {e}. Falling back to InMemoryEmbedder.")
                self.use_fallback = True

        if self.use_fallback:
            self.underlying = InMemoryEmbedder()

    def index_repo(self, repo_url: str, files: List[Dict]) -> int:
        if self.use_fallback:
            return self.underlying.index_repo(repo_url, files)

        collection_name = get_repo_id(repo_url)
        try:
            self.client.delete_collection(collection_name)
        except Exception:
            pass

        collection = self.client.create_collection(
            name=collection_name,
            embedding_function=self.embed_fn,
            metadata={"repo_url": repo_url}
        )

        all_chunks = []
        for f in files:
            chunks = chunk_file(f["path"], f["content"])
            all_chunks.extend(chunks)

        if not all_chunks:
            return 0

        batch_size = 500
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i + batch_size]
            collection.add(
                ids=[c["id"] for c in batch],
                documents=[c["text"] for c in batch],
                metadatas=[c["metadata"] for c in batch]
            )

        print(f"[Embedder] Indexed {len(all_chunks)} chunks from {len(files)} files via ChromaDB")
        return len(all_chunks)

    def search(self, repo_url: str, question: str, top_k: int = 5) -> List[Dict]:
        if self.use_fallback:
            return self.underlying.search(repo_url, question, top_k)

        collection_name = get_repo_id(repo_url)
        try:
            collection = self.client.get_collection(
                name=collection_name,
                embedding_function=self.embed_fn
            )
        except Exception:
            return []

        results = collection.query(
            query_texts=[question],
            n_results=min(top_k, collection.count())
        )

        chunks = []
        for i, doc in enumerate(results["documents"][0]):
            chunks.append({
                "text": doc,
                "path": results["metadatas"][0][i]["path"],
                "distance": results["distances"][0][i]
            })

        return chunks

    def has_repo(self, repo_url: str) -> bool:
        if self.use_fallback:
            return self.underlying.has_repo(repo_url)

        collection_name = get_repo_id(repo_url)
        try:
            col = self.client.get_collection(collection_name)
            return col.count() > 0
        except Exception:
            return False
