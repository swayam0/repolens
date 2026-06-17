import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load env variables and map GEMINI_API_KEY to GOOGLE_API_KEY if needed
load_dotenv()
if "GEMINI_API_KEY" in os.environ and "GOOGLE_API_KEY" not in os.environ:
    os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

def query_vectorstore(question: str, vectorstore):
    """
    Retrieves the top 4 relevant chunks from the vectorstore,
    constructs a prompt for Gemini-1.5-flash with the source context,
    and returns the model's answer along with the sources.
    """
    # Retrieve top 4 chunks
    docs = vectorstore.similarity_search(question, k=4)
    
    # Format the context for the prompt and extract source details
    context_blocks = []
    sources = []
    
    for doc in docs:
        source_file = doc.metadata.get("source", "unknown")
        lines = doc.metadata.get("lines", "unknown")
        content = doc.page_content
        
        context_blocks.append(f"Source: {source_file} (Lines: {lines})\n```\n{content}\n```")
        sources.append({
            "file": f"{source_file} (L{lines})",
            "snippet": content
        })
        
    context_str = "\n\n".join(context_blocks)
    
    # Initialize Gemini-1.5-flash LLM
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    # Build prompt
    prompt = f"""You are RepoLens, a code assistant. You have been given chunks of code from a repository.
Your task is to answer the user's question about the repository based on these chunks.

Cite the file names and lines clearly in your answer (e.g. `[path/to/file.py (L10-20)]`).
If the code snippet doesn't contain enough context to answer the question, state it, but still answer as best as you can with what is given.

---
RETIREVED CODE CONTEXT:
{context_str}
---

USER QUESTION:
{question}

Please answer the question clearly and provide code citations where appropriate.
"""

    response = llm.invoke(prompt)
    
    return {
        "answer": response.content,
        "sources": sources
    }
