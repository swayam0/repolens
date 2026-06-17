import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ingest import ingest_repo
from query import query_vectorstore

app = FastAPI(title="RepoLens Backend", description="Vector-based code repository Q&A system")

# CORS middleware to allow cross-origin requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global in-memory cache for vectorstores keyed by repo_url
vectorstore_cache = {}

class IngestRequest(BaseModel):
    repo_url: str

class QueryRequest(BaseModel):
    repo_url: str
    question: str

@app.post("/ingest")
def ingest(payload: IngestRequest):
    repo_url = payload.repo_url.strip()
    if not repo_url:
        raise HTTPException(status_code=400, detail="Repository URL cannot be empty.")
    
    # If already cached, return success immediately
    if repo_url in vectorstore_cache:
        return {"status": "success", "message": "Repo ingested. Ask your questions."}
    
    try:
        # Clone, chunk, embed and store in-memory FAISS
        vectorstore = ingest_repo(repo_url)
        vectorstore_cache[repo_url] = vectorstore
        return {"status": "success", "message": "Repo ingested. Ask your questions."}
    except Exception as e:
        # Return detail error description
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.post("/query")
def query(payload: QueryRequest):
    repo_url = payload.repo_url.strip()
    question = payload.question.strip()
    
    if not repo_url:
        raise HTTPException(status_code=400, detail="Repository URL cannot be empty.")
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    if repo_url not in vectorstore_cache:
        raise HTTPException(status_code=400, detail="Repo not ingested yet")
        
    try:
        vectorstore = vectorstore_cache[repo_url]
        response = query_vectorstore(question, vectorstore)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
