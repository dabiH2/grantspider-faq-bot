import os
import sys
import hashlib
from pathlib import Path
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
# Dynamically add the project root to sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from config.config import get_config # load configuration utility

load_dotenv()

# Load configuration values
chunk_size = get_config("embedding", "chunk_size", 1000)
chunk_overlap = get_config("embedding", "chunk_overlap", 100)
embedding_model_name = get_config("embedding", "model", "text-embedding-3-small")
vectorstore_dir = get_config("vectorstore", "persist_dir", "vectorstores")
data_dir = Path(get_config("ingestion", "data_dir", "data/GS_grant_sample"))

# Compute config hash to isolate embeddings
config_hash = hashlib.md5(
    f"{chunk_size}_{chunk_overlap}_{embedding_model_name}_{data_dir}".encode()
).hexdigest()

VECTORSTORE_PATH = Path(vectorstore_dir) / f"chroma_index_{config_hash}"
Path(vectorstore_dir).mkdir(exist_ok=True)

def ingest_documents():
    if VECTORSTORE_PATH.exists():
        print(f"🧠 Vectorstore already exists at {VECTORSTORE_PATH} — using cached version.")
        return

    print("📥 Parsing PDFs...")
    docs = []
    for pdf_path in data_dir.glob("*.pdf"):
        loader = PyPDFLoader(str(pdf_path))
        parsed_docs = loader.load()
        for doc in parsed_docs:
            doc.metadata["source_file"] = pdf_path.name
        docs.extend(parsed_docs)

    print(f"📄 Loaded {len(docs)} raw pages")

    print("✂️ Splitting documents...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " "]
    )
    split_docs = splitter.split_documents(docs)

    print(f"🔢 {len(split_docs)} chunks generated")

    print(f"🧠 Creating embeddings using: {embedding_model_name}")
    embeddings = OpenAIEmbeddings(model=embedding_model_name)

    print(f"💾 Storing vectorstore in {VECTORSTORE_PATH}")
    vectorstore = Chroma.from_documents(split_docs, embeddings, persist_directory=str(VECTORSTORE_PATH))

    print("✅ Ingestion complete.")

if __name__ == "__main__":
    ingest_documents()
