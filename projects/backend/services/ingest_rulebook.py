import os
import json
import re
from datetime import datetime, timezone
from typing import List, Dict

DOCS_RULEBOOK_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "docs", "rulebook-knowledge-base.md")
PROCESSED_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "knowledge_base", "processed")
INDEX_OUTPUT_PATH = os.path.join(PROCESSED_DIR, "rulebook_index.json")

def extract_keywords(text: str) -> List[str]:
    stopwords = {
        "this", "that", "with", "from", "have", "must", "will", "shall", "they", "them", 
        "each", "were", "what", "when", "where", "which", "who", "your", "more", "also", 
        "into", "only", "does", "have", "should", "under", "about"
    }
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    keywords = [w for w in words if w not in stopwords]
    return list(dict.fromkeys(keywords))

def parse_rulebook_markdown(md_text: str) -> List[Dict]:
    chunks = []
    current_section = "Section 1.0"
    current_title = "General Event Overview"
    current_lines = []
    
    lines = md_text.split('\n')
    
    for line in lines:
        stripped = line.strip()
        
        # Split on section headings (## or ###) but skip Section 11 from standard chunk index so it doesn't pollute normal questions
        if stripped.startswith("## ") or stripped.startswith("### "):
            if "11. Unspecified Information Handling" in stripped:
                continue

            if current_lines:
                content_text = "\n".join(current_lines).strip()
                if content_text:
                    chunks.append(create_chunk_object(current_section, current_title, content_text))
                current_lines = []
            
            heading_title = re.sub(r'^[#]+\s*', '', stripped)
            sec_match = re.search(r'(\d+(\.\d+)?)', heading_title)
            if sec_match:
                current_section = f"Section {sec_match.group(1)}"
            
            current_title = heading_title
        else:
            if stripped and not stripped.startswith("---"):
                current_lines.append(stripped)
                
    if current_lines:
        content_text = "\n".join(current_lines).strip()
        if content_text:
            chunks.append(create_chunk_object(current_section, current_title, content_text))
            
    return chunks

def create_chunk_object(section: str, title: str, content: str) -> Dict:
    keywords = extract_keywords(title + " " + content)
    
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', content) if s.strip()]
    concise_answer = " ".join(sentences[:5]) if sentences else content[:400]
    
    return {
        "id": f"chunk_{abs(hash(title + content))}",
        "section": section,
        "title": title,
        "keywords": keywords,
        "content": content,
        "answer": concise_answer
    }

def ingest_and_build_index() -> Dict:
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    
    if not os.path.exists(DOCS_RULEBOOK_PATH):
        raise FileNotFoundError(f"Rulebook file not found at {DOCS_RULEBOOK_PATH}")
        
    with open(DOCS_RULEBOOK_PATH, "r", encoding="utf-8") as f:
        md_content = f.read()
        
    chunks = parse_rulebook_markdown(md_content)
    
    index_data = {
        "metadata": {
            "source_document": "docs/rulebook-knowledge-base.md",
            "version": "1.0",
            "ingested_at": datetime.now(timezone.utc).isoformat(),
            "total_chunks": len(chunks)
        },
        "chunks": chunks
    }
    
    with open(INDEX_OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(index_data, f, indent=2)
        
    print(f"Successfully processed Rulebook PDF/Markdown. Created {len(chunks)} knowledge chunks at {INDEX_OUTPUT_PATH}")
    return index_data

if __name__ == "__main__":
    ingest_and_build_index()
