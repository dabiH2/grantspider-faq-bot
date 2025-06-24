import os
import sys

# Add project root to sys.path to locate config module
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from config.config import get_config
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# Load LLM config for re-ranker
model_name = get_config("llm", "re_ranker", {}).get("model", "gpt-4-turbo")
temperature = get_config("llm", "re_ranker", {}).get("temperature", 0.3)

llm = ChatOpenAI(model=model_name, temperature=temperature)

def re_rank_answers(state):
    question = state["question"]
    drafts = state["draft_answers"]

    formatted_drafts = "\n\n".join(
        f"Answer {i+1}:\n{a}" for i, a in enumerate(drafts)
    )

    prompt = f"""
You are an assistant helping a grant applicant. The user asked:

"{question}"

Here are several candidate answers:
{formatted_drafts}

Choose the best answer based on clarity, completeness, and faithfulness to the documents. Output the full content of the best answer, excluding the answer number.
"""

    result = llm.invoke([HumanMessage(content=prompt)])
    sources = list({doc.metadata.get("source_file", "unknown") for doc in state.get("docs", [])})

    return {
        "answer": result.content.strip(),
        "sources": sources,
        "chat_history": state["chat_history"],
    }
