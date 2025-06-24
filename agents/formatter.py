import os
import sys
import re
from typing import Dict

# Add project root to sys.path to locate config module
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from config.config import get_config
import spacy
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

# Load spaCy for sentence splitting
nlp = spacy.load("en_core_web_sm")
embedder = OpenAIEmbeddings(model=get_config("embedding", "model", "text-embedding-3-small"))

def format_response(state: Dict) -> Dict:
    answer = state["answer"]
    docs = state["docs"]

    # Extract sentences from the answer
    sentences = [sent.text.strip() for sent in nlp(answer).sents if sent.text.strip()]
    sentence_embeddings = [embedder.embed_query(sent) for sent in sentences]
    doc_embeddings = [embedder.embed_query(doc.page_content) for doc in docs]

    from numpy import dot
    from numpy.linalg import norm

    sentence_to_doc_idx = []
    for sent_emb in sentence_embeddings:
        similarities = [dot(sent_emb, doc_emb) / (norm(sent_emb) * norm(doc_emb)) for doc_emb in doc_embeddings]
        best_idx = int(similarities.index(max(similarities)))
        sentence_to_doc_idx.append(best_idx)

    doc_idx_to_num = {}
    source_map = {}
    next_number = 1
    formatted_output = []

    numbered_list_items = []
    bullet_list_items = []
    inside_numbered = False
    inside_bullet = False

    for i, sentence in enumerate(sentences):
        doc_idx = sentence_to_doc_idx[i]
        doc = docs[doc_idx]
        doc_id = (doc.metadata.get("source_file", "unknown"), doc.metadata.get("page", "n/a"))

        if doc_id not in doc_idx_to_num:
            doc_idx_to_num[doc_id] = next_number
            source_map[next_number] = {
                "file": doc.metadata.get("source_file", "unknown"),
                "page": doc.metadata.get("page", "n/a"),
                "content": doc.page_content
            }
            next_number += 1

        citation = doc_idx_to_num[doc_id]
        tagged = f'{sentence}[^source{citation}]'

        is_numbered = bool(re.match(r"^\d+\.\s+", sentence))
        is_bullet = bool(re.match(r"^[-\u2022\*]\s+", sentence))

        if is_numbered:
            if inside_bullet:
                formatted_output.append("\n" + "\n".join(bullet_list_items))
                bullet_list_items = []
                inside_bullet = False
            numbered_list_items.append(f"1. {tagged}")
            inside_numbered = True

        elif is_bullet:
            if inside_numbered:
                formatted_output.append("\n" + "\n".join(numbered_list_items))
                numbered_list_items = []
                inside_numbered = False
            bullet_list_items.append(f"- {tagged}")
            inside_bullet = True

        else:
            if inside_numbered:
                formatted_output.append("\n" + "\n".join(numbered_list_items))
                numbered_list_items = []
                inside_numbered = False
            if inside_bullet:
                formatted_output.append("\n" + "\n".join(bullet_list_items))
                bullet_list_items = []
                inside_bullet = False
            formatted_output.append(tagged)

    if inside_numbered and numbered_list_items:
        formatted_output.append("\n" + "\n".join(numbered_list_items))
    if inside_bullet and bullet_list_items:
        formatted_output.append("\n" + "\n".join(bullet_list_items))

    # Append footnotes at the end
    footnotes = [f"[^source{num}]: {entry['file']} (page {entry['page']})" for num, entry in source_map.items()]

    formatted_answer = "\n\n".join(formatted_output + ["\n"] + footnotes)

    return {
        "answer": formatted_answer,
        "sources": state.get("sources", []),
        "citations": source_map,
        "docs": docs,
        "chat_history": state.get("chat_history", []),
    }
