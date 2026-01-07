import requests
from bs4 import BeautifulSoup
import re
import time
import faiss
import numpy as np
from typing import List
from ollama import embed

# --- Configuration ---
HEADERS = {"User-Agent": "SilksongEmbedCrawler/1.0"}
EMBED_MODEL = "mxbai-embed-large"
MAX_CHARS = 1200  # safe chunk size

# Multi-source definition
SOURCES = [
    {"name": "Hollow Knight Wiki", "start": "https://hollowknight.fandom.com/wiki/Hollow_Knight_Wiki"},
    {"name": "Silksong Wiki", "start": "https://hollowknight.wiki"},
    {"name": "Team Cherry Blog", "start": "https://teamcherry.com.au/blog/"},
]

REDDIT_SUBREDDIT = "HollowKnight"
REDDIT_LIMIT = 50

# --- Scraper Helpers ---
def get_soup(url: str) -> BeautifulSoup:
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

def extract_text(soup: BeautifulSoup) -> str:
    content = soup.find("div", {"id": "mw-content-text"}) or soup.find("article")
    if not content:
        return ""
    for bad in content.find_all(["table","sup","script","style","nav","aside"]):
        bad.decompose()
    texts = [tag.get_text(strip=True) for tag in content.find_all(["p", "li"])]
    return " ".join(texts)

def get_internal_links(soup: BeautifulSoup) -> List[str]:
    links = []
    for a in soup.select("a[href^='/wiki/'], a[href^='/w/']"):
        href = a.get("href")
        if href and not href.startswith(("/wiki/File:", "/wiki/Help:", "/wiki/Talk:")):
            if href.startswith("/"):
                base = "https://hollowknight.fandom.com"  # fallback
                links.append(base + href)
            else:
                links.append(href)
    return list(set(links))

# --- Reddit Scraping ---
def scrape_reddit(subreddit=REDDIT_SUBREDDIT, limit=REDDIT_LIMIT) -> List[str]:
    url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    data = r.json()
    texts = []
    for post in data["data"]["children"]:
        title = post["data"]["title"]
        body = post["data"].get("selftext", "")
        combined = title + ". " + body
        texts.append(combined)
    print(f"📝 Scraped {len(texts)} Reddit posts from r/{subreddit}")
    return texts

# --- Token-Safe Chunking ---
def safe_chunk(text: str, max_chars=MAX_CHARS) -> List[str]:
    chunks, current = [], ""
    for sentence in re.split(r'(?<=[.!?]) +', text):
        if len(current) + len(sentence) <= max_chars:
            current += " " + sentence
        else:
            if current.strip():
                chunks.append(current.strip())
            current = sentence
    if current.strip():
        chunks.append(current.strip())
    return chunks

# --- Embeddings ---
def embed_texts(texts: List[str]) -> np.ndarray:
    all_vectors = []
    batch_size = 8
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        print(f"📦 Embedding batch {i//batch_size + 1} / {(len(texts) + batch_size - 1)//batch_size}")
        try:
            result = embed(model=EMBED_MODEL, input=batch)
            vectors = result["embeddings"]
            for vec in vectors:
                all_vectors.append(np.array(vec).astype("float32"))
        except Exception as e:
            print("⚠️ Embedding error:", e)
            continue
        time.sleep(0.2)
    return np.stack(all_vectors)

# --- FAISS Save/Load ---
def save_faiss(embeddings: np.ndarray, chunks: List[str], prefix="hkwiki_multisource"):
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    faiss.write_index(index, f"{prefix}.idx")
    with open(f"{prefix}_chunks.txt", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(c.replace("\n"," ") + "\n<<<chunk>>>\n")

def load_faiss(prefix="hkwiki_multisource"):
    index = faiss.read_index(f"{prefix}.idx")
    with open(f"{prefix}_chunks.txt", "r", encoding="utf-8") as f:
        raw = f.read()
    texts = raw.split("\n<<<chunk>>>\n")
    return index, texts

# --- Crawl Wikis ---
def crawl_wiki(source, max_pages=50) -> List[str]:
    print(f"\n🌐 Crawling wiki source: {source['name']}")
    visited, queue, chunks = set(), [source["start"]], []

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        if url in visited:
            continue
        try:
            soup = get_soup(url)
            text = extract_text(soup)
            for chunk in safe_chunk(text):
                chunks.append(chunk)

            for link in get_internal_links(soup):
                if link not in visited and link not in queue:
                    queue.append(link)

            visited.add(url)
            time.sleep(0.4)
        except Exception as e:
            print("⚠️ Scrape failed:", e)
            continue
    print(f"📝 Collected {len(chunks)} chunks from {source['name']}")
    return chunks

# --- Main Multi-Source Crawl + Index ---
def crawl_and_index():
    all_chunks = []

    # 1. Crawl wikis
    for src in SOURCES:
        wiki_chunks = crawl_wiki(src, max_pages=50)
        all_chunks.extend(wiki_chunks)

    # 2. Add Reddit
    reddit_texts = scrape_reddit()
    for txt in reddit_texts:
        all_chunks.extend(safe_chunk(txt))

    print(f"🧠 Total chunks from all sources: {len(all_chunks)}")

    # 3. Embed and save
    print("📦 Creating embeddings...")
    vectors = embed_texts(all_chunks)

    print("💾 Saving FAISS index...")
    save_faiss(vectors, all_chunks)

    print("✅ Done! Multi-source FAISS index ready.")

if __name__ == "__main__":
    crawl_and_index()
