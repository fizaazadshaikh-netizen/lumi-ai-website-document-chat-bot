# 💜 Lumi AI

**Turn your documents into conversations.**

Lumi AI is an intelligent document chatbot that lets you upload files, process website content, and ask questions using Retrieval-Augmented Generation (RAG).

### ✨ Features

- 📄 Document upload
- 🌐 Website URL processing
- 🧠 Semantic search with FAISS
- 💬 AI-powered answers using Groq
- 🔐 User authentication
- 📚 Personal knowledge base and chat history

### 🛠️ Tech Stack

`Python` · `FastAPI` · `Streamlit` · `Groq` · `LangChain` · `FAISS` · `SQLite`

### 🚀 Quick Start

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

**2. Configure environment**

Create a `.env` file using `.env.example` and add your API credentials.

**3. Start the backend**

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

**4. Start the frontend**

```bash
streamlit run frontend/app.py
```

Open `http://localhost:8501`.

### 👩🏻‍💻 Developer

**Fiza Shaikh**

AI/ML Research Intern

---

<p align="center">
  Made with 💜 and Python
  <br/>
  <strong>Lumi AI — Your knowledge, beautifully connected.</strong>
</p>
