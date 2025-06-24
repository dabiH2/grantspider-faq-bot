from langgraph.graph import END, StateGraph
from typing import TypedDict, List
from agents.retriever import retrieve_documents
from agents.reasoner import reason_over_documents
from agents.formatter import format_response
from agents.re_ranker import re_rank_answers
from langchain_core.documents import Document
from langchain_core.messages import BaseMessage

from langchain_core.messages import BaseMessage


class GraphState(TypedDict):
    question: str
    docs: List[Document]
    context: str
    draft_answers: List[str]
    answer: str
    sources: List[str]
    citations: dict
    chat_history: List[BaseMessage]
    


workflow = StateGraph(GraphState)
workflow.add_node("retriever", retrieve_documents)
workflow.add_node("reasoner", reason_over_documents)
workflow.add_node("re_ranker", re_rank_answers)
workflow.add_node("formatter", format_response)

workflow.set_entry_point("retriever")
workflow.add_edge("retriever", "reasoner")
workflow.add_edge("reasoner", "re_ranker")
workflow.add_edge("re_ranker", "formatter")
workflow.set_finish_point("formatter")


graph = workflow.compile()

if __name__ == "__main__":
    print("🤖 LangGraph multi-agent bot ready.")
    history: list[BaseMessage] = []

    while True:
        user_input = input("\n❓ You: ")
        if user_input.lower() in {"exit", "quit"}:
            break

        result = graph.invoke({
            "question": user_input,
            "chat_history": history
        })

        print(f"\n🤖 Answer: {result['answer']}")
        print(f"📄 Sources: {', '.join(result['sources'])}")

        # 🧠 Update history
        history = result["chat_history"]

