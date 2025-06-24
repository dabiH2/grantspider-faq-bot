# Build Notes — GrantSpider FAQ Bot

## ✅ Overview
This document outlines key technical decisions, implementation details, and improvements made during the development of the GrantSpider LangGraph-based multi-agent FAQ assistant.

---

## ⚙️ Key Features

- **Multi-agent architecture** using LangGraph
- **Semantic retrieval** with metadata-aware SelfQueryRetriever
- **Configurable ingestion pipeline** with persistent embedding cache
- **Multi-round conversational memory**
- **Re-ranking of answers** using LLM-based scoring
- **Sentence-level source citation** via vector similarity
- **Fully containerized and deployable** via Docker
- **Streamlit UI** with persistent chat state and chat history management
- **Modular config** support using `config/config.yaml` and utility access layer

---

## 🧱 Modular Components

### 🧠 Agents
- `retriever`: hybrid MMR-based vector search (Chroma + metadata-aware)
- `reasoner`: generates multiple answer styles using document context + history
- `re_ranker`: selects the best response using an LLM-based judge
- `formatter`: adds inline numbered citations and maps them to full context

### 🗃️ Ingestion Pipeline
- Ingests PDFs using `PyPDFLoader`
- Splits text using `RecursiveCharacterTextSplitter`
- Stores embeddings in versioned Chroma vectorstores
- Hashes config values *and* data path to uniquely identify vectorstore directories

### 💬 Conversational UI
- Streamlit-based chat with:
  - Persistent multi-chat memory
  - Rename/save/load chat histories
  - Document source expanders by filename and page
  - Superscript citation tags linked to inline source previews

---

## 📦 Dockerization

- Supports Docker Compose with persistent volumes
- `.env` file specifies `OPENAI_API_KEY`
- Mounted volumes persist:
  - `data/` — source PDFs
  - `vectorstores/` — embedding cache
  - `chats/` — user sessions
- Mount locations defined in `docker-compose.yml`

---

## ⚠️ Limitations and Assumptions

- **Cold start latency**: First answer after loading documents may take 10–20 seconds, especially on large PDFs.
- **Not optimized for speed**: Emphasis was on quality and interpretability of answers, assuming non-time-critical use.
- **Best-effort citations**: Sentence-to-source mapping uses cosine similarity between sentence and chunk embeddings; accuracy depends on semantic overlap.
- **Requires internet access** for OpenAI model and embedding API calls.
- **English-only**: Current pipeline assumes English-language grant documents.
- **Parsing**: The chatbot may present occasional faulty answer parsing.

---

## 🧪 Future Improvements

- Incorporate hybrid (sparse+dense) retrieval
- Improve confidence scoring and transparency for citations
- Add follow-up question memory
- Support multilingual PDF ingestion
- Add admin dashboard for vectorstore/cache management

