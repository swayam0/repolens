import os
import shutil
import tempfile
from git import Repo
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Load env variables and map GEMINI_API_KEY to GOOGLE_API_KEY if needed
load_dotenv()
if "GEMINI_API_KEY" in os.environ and "GOOGLE_API_KEY" not in os.environ:
    os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]

def ingest_repo(repo_url: str):
    """
    Clones a public GitHub repository, processes code files, chunks them,
    embeds them using Gemini embeddings, and stores them in an in-memory FAISS vectorstore.
    """
    # Create a temporary directory within the workspace to clone the repository
    workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    temp_root = os.path.join(workspace_dir, "temp_repos")
    os.makedirs(temp_root, exist_ok=True)
    
    # Generate a unique directory name for this repository clone
    temp_dir = tempfile.mkdtemp(dir=temp_root)
    
    try:
        # Clone the repo
        print(f"Cloning {repo_url} into {temp_dir}...")
        Repo.clone_from(repo_url, temp_dir, depth=1)
        
        # Prepare list of documents
        documents = []
        skip_dirs = {'.git', 'node_modules', '__pycache__'}
        skip_exts = {'.png', '.jpg', '.jpeg', '.svg', '.ico', '.lock', '.bin'}
        
        # Setup text splitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )
        
        # Walk through files
        for root, dirs, files in os.walk(temp_dir):
            # Modify dirs in-place to avoid walking skipped directories
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                _, ext = os.path.splitext(file)
                if ext.lower() in skip_exts:
                    continue
                
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, temp_dir)
                
                # Check path parts just to be absolutely sure
                parts = rel_path.split(os.sep)
                if any(part in skip_dirs for part in parts):
                    continue
                
                try:
                    # Read the file content
                    with open(file_path, 'r', encoding='utf-8', errors='strict') as f:
                        content = f.read()
                except Exception:
                    # Skip if unreadable (e.g. binary or encoding issues)
                    continue
                
                # Split the content into chunks
                chunks = splitter.split_text(content)
                
                # For each chunk, calculate the line numbers and add metadata
                last_char_idx = 0
                for chunk in chunks:
                    idx = content.find(chunk, last_char_idx)
                    if idx == -1:
                        idx = content.find(chunk)
                    if idx != -1:
                        start_line = content.count('\n', 0, idx) + 1
                        end_line = start_line + chunk.count('\n')
                        last_char_idx = idx + len(chunk)
                    else:
                        start_line = 1
                        end_line = 1
                    
                    line_range = f"{start_line}-{end_line}"
                    
                    documents.append({
                        "text": chunk,
                        "metadata": {
                            "source": rel_path,
                            "lines": line_range
                        }
                    })
                    
        if not documents:
            raise ValueError("No readable code files found in the repository.")
            
        print(f"Processed {len(documents)} chunks. Creating FAISS vectorstore...")
        
        # Embed and index using Gemini
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        
        texts = [doc["text"] for doc in documents]
        metadatas = [doc["metadata"] for doc in documents]
        
        vectorstore = FAISS.from_texts(
            texts=texts,
            embedding=embeddings,
            metadatas=metadatas
        )
        
        return vectorstore
        
    finally:
        # Clean up cloned files to avoid disk usage
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
            print(f"Cleaned up temp directory: {temp_dir}")
