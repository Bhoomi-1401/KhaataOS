# 📒 KhaataOS: a Hinglish udhaar assistant

**Type an entry the way a shopkeeper would say it. KhaataOS turns it into a ledger record.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Open%20App-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white)](https://khaataos-bhoomi.streamlit.app/)

> "ramesh ne 700 liye kl, diwali tak dega"  
> → Ramesh · ₹700 · taken yesterday · due on Diwali

⚠️ This is a demo prototype with shared data. Please use made-up names only.

## ✨ Features

- **Hinglish entry:** reads names, amounts and dates, including "kal", "parso" and festivals
- **Confirm before saving:** you check what the model understood
- **Payments:** splits them across debts and handles extra money as advance or bonus
- **Reminders:** message tone depends on the due date, with a WhatsApp button
- **Sawaal:** ask "kiska late hai?" and the model uses MCP tools to read the ledger
- **Customer notes:** semantic search over notes (RAG)
- **Bin:** restore deleted entries, or remove them permanently

## 🏗️ How it works

```mermaid
flowchart LR
    U[User] --> S[Streamlit app]
    S -->|entry text| L[Nemotron on NVIDIA]
    L --> C[Date and rule checks]
    C -->|after confirm| D[(Neon Postgres)]
    S -->|question| A[Agent]
    A --> L
    A --> M[MCP server]
    M --> D
    M --> E[multilingual-e5-small]
```

## 🧰 Tech stack

Python · Streamlit · PostgreSQL (Neon) · MCP · NVIDIA API (Nemotron) · sentence-transformers

## 🧠 Design decisions

- **The model never calculates dates.** It copies the date words and Python resolves them.
- **Nothing from a typed entry is saved without confirmation.**
- **The question-answering agent cannot change the ledger.**
- **Similarity scores were not enough.** In a small test of six questions, an unanswerable question scored higher than some answerable ones. So the LLM decides whether a note answers the question.

## 🧪 Testing

The project has scripts for entry extraction, question answering, notes search and answer grounding.

```bash
python run_tests.py
python run_ask_test.py
python run_rag_tests.py
python run_grounding_tests.py
```

These are development tests, not a measure of accuracy on unseen sentences.

## 🚀 Run locally

```bash
git clone https://github.com/Bhoomi-1401/KhaataOS.git
cd KhaataOS
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml`:

```toml
DATABASE_URL = "your-neon-connection-string"
NVIDIA_API_KEY = "your-nvidia-key"
LLM_MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
```

Then:

```bash
python setup_neon.py
streamlit run app.py
```

## 🚧 Known limitations

- Vague dates such as "agle hafte" are marked unclear
- "diye" can misread a loan given by the shopkeeper as a payment
- Customers with the same name are not told apart
- The grounding check verifies numbers, but not invented words
- No login, so all visitors share one khata
- Hosted models and free tiers can change or go down

## 👩‍💻 Author

**Bhoomi Thakur**, B.Tech AI Engineering student