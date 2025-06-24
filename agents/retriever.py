import os
import sys
import hashlib
from pathlib import Path
from dotenv import load_dotenv
from langchain.chains.query_constructor.schema import AttributeInfo
from langchain.retrievers.self_query.base import SelfQueryRetriever
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
# Dynamically add the project root to sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from config.config import get_config # load configuration utility

load_dotenv()

# ────────────────────────────────
# Load config values
chunk_size = get_config("embedding", "chunk_size", 1000)
chunk_overlap = get_config("embedding", "chunk_overlap", 100)
embedding_model_name = get_config("embedding", "model", "text-embedding-3-small")
vectorstore_dir = get_config("vectorstore", "persist_dir", "vectorstores")
retriever_model = get_config("llm", "retriever.model", "gpt-4-turbo")
retriever_temp = get_config("llm", "retriever.temperature", 0.0)
retriever_k = get_config("retriever", "top_k", 8)
data_dir = get_config("ingestion", "data_dir", "data/GS_grant_sample")


# ────────────────────────────────
# Hash for vectorstore
config_hash = hashlib.md5(
    f"{chunk_size}_{chunk_overlap}_{embedding_model_name}_{data_dir}".encode()
).hexdigest()
VECTORSTORE_PATH = Path(vectorstore_dir) / f"chroma_index_{config_hash}"

# ────────────────────────────────
# Load vectorstore
embedding_model = OpenAIEmbeddings(model=embedding_model_name)
vectorstore = Chroma(
    persist_directory=str(VECTORSTORE_PATH),
    embedding_function=embedding_model,
)

# ────────────────────────────────
# Metadata schema
metadata_field_info = [
    AttributeInfo(
        name="source_file",
        description="The filename of the document this chunk came from.",
        type="string"
    ),
    AttributeInfo(
        name="page",
        description="The page number of the document.",
        type="integer"
    ),
]

# ────────────────────────────────
# Build retriever
retriever = SelfQueryRetriever.from_llm(
    llm=ChatOpenAI(model=retriever_model, temperature=retriever_temp),
    vectorstore=vectorstore,
    document_contents="Grant documentation including FAQs, calls, templates, and guides.",
    metadata_field_info=metadata_field_info,
    search_type="mmr",
    search_kwargs={"k": retriever_k}
)

# ────────────────────────────────
# LangGraph interface
def retrieve_documents(state):
    question = state["question"]
    docs = retriever.invoke(question)
    return {
        "docs": docs,
        "chat_history": state.get("chat_history", []),
    }
