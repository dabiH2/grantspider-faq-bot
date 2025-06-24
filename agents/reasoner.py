import os
import sys
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from config.config import get_config

# Add project root to sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Load LLM config
model_name = get_config("llm", "reasoner", {}).get("model", "gpt-4-turbo")
temperature = get_config("llm", "reasoner", {}).get("temperature", 0.0)
llm = ChatOpenAI(model=model_name, temperature=temperature)

def reason_over_documents(state):
    question = state["question"]
    docs = state["docs"]
    chat_history = state.get("chat_history", [])

    context = "\n\n".join(
        f"[{doc.metadata.get('source_file', 'unknown')}]\n{doc.page_content}"
        for doc in docs
    )

    drafts = []
    for style in ["concise", "detailed", "bullet"]:
        prompt = f"""
Answer the following question using only the provided context.
Style: {style}

Question: {question}
Context:
{context}
"""
        messages = chat_history + [HumanMessage(content=prompt)]
        response = llm.invoke(messages)
        drafts.append(response.content.strip())

    return {
        "context": context,
        "draft_answers": drafts,
        "chat_history": chat_history,
    }
