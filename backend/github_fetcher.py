"""
github_fetcher.py
Fetches file tree and raw content from any public GitHub repo.
"""

import httpx
import base64
import asyncio
from typing import List, Dict

GITHUB_API = "https://api.github.com"

# File extensions we care about (skip binaries, lock files, etc.)
ALLOWED_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go",
    ".rs", ".cpp", ".c", ".h", ".cs", ".rb", ".php",
    ".md", ".yml", ".yaml", ".json", ".env.example",
    ".html", ".css", ".sh", ".sql"
}

SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".next",
    "dist", "build", ".venv", "venv", "env"
}

MAX_FILE_SIZE_KB = 100  # skip files larger than this


def parse_github_url(url: str) -> tuple[str, str]:
    """Extract owner and repo from a GitHub URL."""
    url = url.strip().rstrip("/")
    # Handle formats: https://github.com/owner/repo or owner/repo
    if "github.com" in url:
        parts = url.split("github.com/")[-1].split("/")
    else:
        parts = url.split("/")
    
    if len(parts) < 2:
        raise ValueError("Invalid GitHub URL. Expected format: https://github.com/owner/repo")
    
    return parts[0], parts[1]


async def get_default_branch(owner: str, repo: str, headers: dict) -> str:
    """Get the default branch of a repo."""
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{GITHUB_API}/repos/{owner}/{repo}", headers=headers)
        r.raise_for_status()
        return r.json().get("default_branch", "main")


async def get_file_tree(owner: str, repo: str, branch: str, headers: dict) -> List[Dict]:
    """Get the full recursive file tree from GitHub."""
    async with httpx.AsyncClient() as client:
        url = f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
        r = await client.get(url, headers=headers)
        r.raise_for_status()
        data = r.json()
        
        if data.get("truncated"):
            print("[Warning] Repo tree is truncated — very large repo.")
        
        return data.get("tree", [])


def should_include_file(path: str, size: int) -> bool:
    """Filter out unwanted files."""
    # Skip directories in the path
    parts = path.split("/")
    for part in parts[:-1]:
        if part in SKIP_DIRS:
            return False
    
    # Check extension
    filename = parts[-1]
    ext = "." + filename.split(".")[-1] if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return False
    
    # Skip large files
    if size > MAX_FILE_SIZE_KB * 1024:
        return False
    
    return True


async def fetch_file_content(owner: str, repo: str, path: str, headers: dict) -> str | None:
    """Fetch raw content of a single file."""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}"
            r = await client.get(url, headers=headers)
            r.raise_for_status()
            data = r.json()
            
            if data.get("encoding") == "base64":
                content = base64.b64decode(data["content"]).decode("utf-8", errors="replace")
                return content
    except Exception as e:
        print(f"[Skipped] {path}: {e}")
    return None


async def fetch_repo(github_url: str, github_token: str = None) -> List[Dict]:
    """
    Main function: fetch all relevant files from a GitHub repo.
    Returns a list of { path, content } dicts.
    """
    owner, repo = parse_github_url(github_url)
    
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    if github_token:
        headers["Authorization"] = f"Bearer {github_token}"
    
    print(f"[RepoLens] Fetching {owner}/{repo}...")
    
    branch = await get_default_branch(owner, repo, headers)
    print(f"[RepoLens] Default branch: {branch}")
    
    tree = await get_file_tree(owner, repo, branch, headers)
    
    # Filter to relevant files only
    files_to_fetch = [
        item for item in tree
        if item["type"] == "blob" and should_include_file(item["path"], item.get("size", 0))
    ]
    
    print(f"[RepoLens] Found {len(files_to_fetch)} relevant files (filtered from {len(tree)} total)")
    
    # Fetch files concurrently in batches of 10
    results = []
    batch_size = 10
    for i in range(0, len(files_to_fetch), batch_size):
        batch = files_to_fetch[i:i + batch_size]
        tasks = [fetch_file_content(owner, repo, f["path"], headers) for f in batch]
        contents = await asyncio.gather(*tasks)
        
        for file_meta, content in zip(batch, contents):
            if content:
                results.append({
                    "path": file_meta["path"],
                    "content": content,
                    "size": file_meta.get("size", 0)
                })
    
    print(f"[RepoLens] Successfully fetched {len(results)} files")
    return results
