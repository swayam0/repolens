"""
codex.py — RepoLens
Sends retrieved code chunks + user question to Codex and returns an answer.
"""

from openai import AsyncOpenAI
from typing import List, Dict
import os

client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY") or "sk-dummy-openai-key-for-startup-resilience"
)

SYSTEM_PROMPT = """You are RepoLens, an expert AI assistant that helps developers understand codebases.

You are given:
1. A developer's question about a codebase
2. Relevant code snippets retrieved from that codebase (with file paths)

Your job is to:
- Answer the question clearly and directly
- Reference specific files and line context when relevant
- Explain how things work, not just where they are
- Be concise but complete — developers hate fluff
- If the context doesn't contain enough info, say so honestly

Format your answer in markdown. Use code blocks for any code references."""


def build_context(chunks: List[Dict]) -> str:
    """Format retrieved chunks into a readable context block."""
    context_parts = []
    for chunk in chunks:
        context_parts.append(
            f"### File: `{chunk['path']}`\n```\n{chunk['text']}\n```"
        )
    return "\n\n".join(context_parts)


async def ask_codex(question: str, chunks: List[Dict]) -> str:
    """
    Send question + relevant code chunks to Codex.
    Returns the answer as a markdown string.
    """
    if not chunks:
        return "I couldn't find relevant code in this repo for your question. Try rephrasing or asking about a specific file."

    context = build_context(chunks)

    user_message = f"""Question: {question}

Relevant code from the repository:

{context}

Please answer the question based on the code above."""

    try:
        response = await client.chat.completions.create(
            model="gpt-4o",  # swap to codex model once available in your account
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.2,  # low temp = factual, precise answers
            max_tokens=1000
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"Error getting answer from Codex: {str(e)}"
