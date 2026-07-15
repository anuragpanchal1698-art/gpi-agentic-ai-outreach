# 🤖 GPI Agentic AI Outreach System

An agentic AI system built during my internship at **Cloud Counselage Pvt. Ltd.**, under the **IAC Vision 2030** initiative, to automate candidate outreach and enrollment for the **Global Professional Internship (GPI)** program.

## 🎯 Problem
GPI is a free program with **no selection criteria** — but reaching millions of potential candidates manually doesn't scale. This system automates outreach and prioritizes underserved youth per IAC Vision 2030's inclusion goals.

## 🧠 How It Works — Multi-Agent Pipeline
1. **Priority Scoring Agent** (rule-based) — scores candidates using first-generation learner status, digital access, language preference, and employment urgency
2. **Outreach Agent** (AI) — writes personalized invitation messages
3. **Nurturing Agent** (AI) — handles follow-ups and enrollment guidance
4. **Translation Agent** (AI) — translates messages into regional languages
5. **Sentiment Agent** (AI) — classifies candidate reply intent
6. **Chatbot Agent** (AI) — answers candidate questions live

## 🖥️ Dashboard Features
- Dual Candidate/Admin modes
- CSV upload + full CRUD lead management
- Interactive map + regional leaderboard
- Analytics (priority/status distribution)
- Multilingual translation (Hindi, Marathi, Tamil, Telugu, Bengali)
- Sentiment classification for candidate replies
- Live GPI chatbot
- PDF/CSV export

## 🛠️ Tech Stack
- **Python**
- **CrewAI** — multi-agent orchestration
- **Ollama (Llama 3.2)** — free, local LLM
- **Streamlit** — dashboard UI
- **Pandas** — data handling

## 🚀 Running Locally

```bash
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
ollama pull llama3.2
python crew_runner.py
streamlit run app.py
```

## 📂 Project Structure