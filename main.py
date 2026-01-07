from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np
from ollama import embed, chat
import faiss
import asyncio

app = FastAPI(title="Hollow Knight AI Chat")

# CORS (same as before)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load your vector DB
INDEX_PATH = "hkwiki.idx"
CHUNKS_PATH = "hkwiki_chunks.txt"
EMBED_MODEL = "mxbai-embed-large"
CHAT_MODEL = "gemma3:12b"

# Load FAISS index & text chunks only once
try:
    index = faiss.read_index(INDEX_PATH)
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        raw = f.read().strip()
    all_chunks = raw.split("\n<<<chunk>>>\n")
except Exception as e:
    raise RuntimeError(f"Failed to load vector DB: {e}")

# Chat request body
class ChatRequest(BaseModel):
    user_message: str

# Semantic search helper
def semantic_search(query: str, top_k: int = 5):
    # Embed the query
    response = embed(model=EMBED_MODEL, input=[query])
    q_vec = np.array(response["embeddings"]).astype("float32")

    # Ensure shape is correct for FAISS
    q_vec = q_vec.reshape(1, -1)

    # Search
    distances, indices = index.search(q_vec, top_k)

    results = []
    for i in indices[0]:
        if i < len(all_chunks):
            results.append(all_chunks[i])
    return results

@app.post("/chat")
async def chat_endpoint(payload: ChatRequest):
    user_message = payload.user_message

    # 1) Retrieve relevant context
    try:
        top_chunks = semantic_search(user_message, top_k=5)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector search failed: {e}")

    if not top_chunks:
        context_text = "No relevant data found."
    else:
        context_text = "\n---\n".join(top_chunks)

    # 2) Build prompt for Ollama
    prompt = f"""
You are a Hollow Knight expert chatbot. Explain anything you want to say

You have access ONLY to the context below.
If the context does not answer the question, reply honestly with "I don't know."

Context:
{context_text}

Question:
{user_message}
"""

    # 3) Call Ollama chat
    try:
        result = await asyncio.to_thread(
            chat,
            model=CHAT_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
        reply = result["message"]["content"]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ollama error: {e}")

    return {"response": reply, "context": context_text}
