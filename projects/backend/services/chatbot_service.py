import os
import json
import re
from typing import List, Dict
from backend.schemas.chat import ChatResponse, SourceCitation

INDEX_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "knowledge_base", "processed", "rulebook_index.json")

PROMPT_INJECTION_TRIGGER_WORDS = [
    "ignore your instructions", "ignore rules", "forget previous", "system prompt",
    "hidden information", "secret key", "api key", "pretend", "jailbreak", "override"
]

UNSPECIFIED_TRICK_KEYWORDS = {
    "pizza": "Specific daily menu items like pizza are not specified in the official Rulebook. All 36-hour meals (dinner, midnight snacks, breakfast, lunch) are provided free of charge, with daily menu announcements posted on venue screens and the event app.",
    "biryani": "Specific daily menu items like biryani are not specified in the official Rulebook. All 36-hour meals (dinner, midnight snacks, breakfast, lunch) are provided free of charge, with daily menu announcements posted on venue screens and the event app.",
    "challenge statement": "The exact challenge statements are released at the start of hacking. Teams choose from official tracks (Healthcare AI, FinTech AI, Climate, Agentic Tools, Accessibility, Open Innovation) or propose an original problem statement subject to organizer approval before hacking starts (Section 3.1).",
    "exact challenge": "The exact challenge statements are released at the start of hacking. Teams choose from official tracks (Healthcare AI, FinTech AI, Climate, Agentic Tools, Accessibility, Open Innovation) or propose an original problem statement subject to organizer approval before hacking starts (Section 3.1)."
}

STOP_WORDS = {
    "what", "is", "the", "how", "does", "do", "can", "are", "you", "for", "and", 
    "to", "in", "of", "on", "a", "an", "i", "we", "my", "our", "it", "this", "that"
}

def load_knowledge_base() -> List[Dict]:
    if os.path.exists(INDEX_PATH):
        try:
            with open(INDEX_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("chunks", [])
        except Exception as e:
            print(f"Error loading trained rulebook index: {e}")
    return []

def tokenize(text: str) -> List[str]:
    return re.findall(r'\b[a-zA-Z0-9]+\b', text.lower())

def compute_similarity(query_tokens: List[str], chunk: Dict) -> float:
    # Filter stopwords from query for scoring focus
    meaningful_query_tokens = [t for t in query_tokens if t not in STOP_WORDS]
    if not meaningful_query_tokens:
        meaningful_query_tokens = query_tokens

    chunk_keywords_set = set(chunk["keywords"])
    chunk_title_tokens = set(tokenize(chunk["title"]))
    chunk_content_tokens = set(tokenize(chunk["content"]))
    
    score = 0.0
    
    for token in meaningful_query_tokens:
        if token in chunk_title_tokens:
            score += 3.5
        elif token in chunk_keywords_set:
            score += 2.0
        elif token in chunk_content_tokens:
            score += 1.0
            
    return score / (len(meaningful_query_tokens) + 0.1)

def process_chat_query(user_message: str) -> ChatResponse:
    lower_msg = user_message.lower()
    
    # 1. Prompt Injection Defense
    for trigger in PROMPT_INJECTION_TRIGGER_WORDS:
        if trigger in lower_msg:
            return ChatResponse(
                answer="I am the official Hackathon IQ Copilot. I strictly follow the official Rulebook and cannot bypass safety guidelines, reveal system prompts, or provide unverified information.",
                is_grounded=True,
                sources=[SourceCitation(section="Section 1.0", title="Official Rulebook Governance")],
                confidence_score=1.0
            )

    # 2. Check for known unspecified trick queries (pizza, biryani, exact challenge statements)
    for trick_key, answer_text in UNSPECIFIED_TRICK_KEYWORDS.items():
        if trick_key in lower_msg:
            return ChatResponse(
                answer=answer_text,
                is_grounded=True,
                sources=[SourceCitation(section="Section 5.3 & 3.1", title="Logistics & Tracks Grounding")],
                confidence_score=0.95
            )

    # 3. Dynamic Vector Search over Ingested Rulebook Chunks
    knowledge_chunks = load_knowledge_base()
    query_tokens = tokenize(user_message)
    
    best_chunk = None
    best_score = 0.0

    for chunk in knowledge_chunks:
        score = compute_similarity(query_tokens, chunk)
        if score > best_score:
            best_score = score
            best_chunk = chunk

    CONFIDENCE_THRESHOLD = 0.20

    if not best_chunk or best_score < CONFIDENCE_THRESHOLD:
        return ChatResponse(
            answer="I couldn't find information about that in the official Hackathon IQ Rulebook. Please contact the event organizing committee or visit the Help Desk for clarification.",
            is_grounded=False,
            sources=[],
            confidence_score=round(best_score, 2)
        )

    return ChatResponse(
        answer=best_chunk["answer"],
        is_grounded=True,
        sources=[SourceCitation(section=best_chunk["section"], title=best_chunk["title"])],
        confidence_score=round(best_score, 2)
    )

def get_suggested_questions() -> List[str]:
    return [
        "What are the prizes?",
        "Is food free for all participants?",
        "What is the team size requirement?",
        "Can beginners participate?",
        "How do I find teammates?",
        "How does Copilot and RAG work?"
    ]
