# GrantSpider FAQ Bot

A multi-agent LangGraph-powered assistant to semantically search and reason over EU grant documentation.

---

## 🚀 Features

- 🔍 Semantic search across multiple grant PDFs
- 🧠 Multi-agent reasoning and answer generation
- 📄 Transparent source citations with page numbers
- 💬 Streamlit-based conversational UI with persistent chat history
- ⚙️ Configurable ingestion with persistent embeddings
- 🐳 Optional Docker deployment with volume-based persistence

---

## ⚙️ Installation (Manual)

```bash
git clone https://github.com/dabiH2/grantspider-faq-bot.git
cd grantspider-faq-bot
python -m venv venv
source venv/bin/activate  # or venv-win\Scripts\activate on Windows
pip install -r requirements.txt
```

---

## 🐳 Deployment with Docker

To run the FAQ bot in a Dockerized environment using Docker Compose:

### 1. Build & Run

```bash
docker-compose up --build
```

This will:
- Build the Docker image
- Start the Streamlit server at http://localhost:8501
- Load environment variables from `.env`
- Mount your local project directory into the container (with volume persistence)

### 2. Requirements

- Docker and Docker Compose installed
- `.env` file with:
  ```
  OPENAI_API_KEY=your-api-key-here
  ```

### 3. Stop

```bash
docker-compose down
```

---

## 📁 Configuration

All runtime and ingestion settings are stored in:

```
config/config.yaml
```

Includes:
- LLM model and temperature per agent
- Embedding chunk size, overlap, and model
- Retrieval method and top-K
- Streamlit and LangGraph behavior

---

## 🧠 Ingesting Documents

Place your grant PDFs in the data folder and update the path in the config file.
Then run:

```bash
python ingestion/ingest.py
```

This will:
- Parse and chunk the documents
- Generate and store embeddings (ChromaDB)
- Skip re-ingesting if embeddings exist for current config

---

## 💬 Running the Assistant

```bash
streamlit run interface/streamlit_app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## ❓ Example Questions

- What is the maximum budget allowed?
- Is co-funding mandatory?
- How is the proposal evaluated?

---

## 🧱 Architecture

- **Retriever**: Hybrid metadata-aware self-query retriever (Chroma)
- **Reasoner**: Generates 3 diverse answer styles from retrieved docs
- **Re-ranker**: Selects best draft based on clarity and completeness
- **Formatter**: Outputs the final response and attaches sources

---

## 📂 Project Structure

```
grantspider-faq-bot/
├── agents/               # Agent logic (retriever, reasoner, etc.)
├── config/               # YAML + access logic
├── core/                 # LangGraph graph setup
├── data/                 # Input PDFs
├── ingestion/            # Vectorstore creation
├── interface/            # Streamlit frontend
├── vectorstores/         # Cached embeddings (auto-generated)
└── requirements.txt
```

---

## 💾 Notes

- Chat history persists across sessions via disk (pickle) upon saving.
- Each embedding run is cached based on a hash of the config embedding settings.
- Supports multiple concurrent chats with rename/save/load

---

## 📬 Contact

For contributions or questions, please reach out with an email to dabi.ai.eng@gmail.com or open an issue.
