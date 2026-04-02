# LangChain Chatbot

A multi-page chatbot application built with **LangChain** and **Streamlit**, powered by **Google Gemini**. Each page demonstrates a different chatbot technique — from basic conversation to RAG-based document querying.

---

## Chatbot Variants

### 1. Basic Chatbot
A simple conversational chatbot. Demonstrates raw LLM interaction, Streamlit session state for chat history, and token streaming for real-time responses.

---

## 🛠️ Tech Stack

- [LangChain](https://langchain.com) — LLM framework
- [Google Gemini](https://aistudio.google.com) — Language model
- [Streamlit](https://streamlit.io) — Frontend

---

## 🚀 Running Locally

**1. Clone the repo**
```bash
git clone https://github.com/devanshx72/langchain-chatbot.git
cd langchain-chatbot
```

**2. Create a virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate
  # Windows: .venv\Scripts\activate 
  # Max: source .venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Add your API key**

Create a `.env` file in the root directory:
```
GOOGLE_API_KEY=your_api_key_here
```
Get a free API key at [aistudio.google.com](https://aistudio.google.com).

> Alternatively, you can enter the API key directly in the sidebar of the app — no `.env` file needed.

**5. Run the app**
```bash
streamlit run Home.py
```

---

## 📁 Project Structure

```
langchain-chatbot/
├── Home.py                        # Landing page
├── pages/
│   ├── 1_Basic_Chatbot.py
├── .env.example                           # (Example .env file)
├── requirements.txt
└── README.md
```

