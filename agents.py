import os
from dotenv import load_dotenv
from crewai import Agent, LLM

load_dotenv()

ollama_llm = LLM(
    model="ollama/llama3.2",
    base_url="http://localhost:11434",
    temperature=0.4
)

outreach_agent = Agent(
    role="Outreach Communication Agent",
    goal="Write warm, personalized first-contact messages to qualified leads",
    backstory=(
        "You are a friendly recruiter for a youth mentorship program. "
        "You write short, encouraging, culturally sensitive messages "
        "(2-4 sentences) inviting candidates to join, referencing their "
        "specific interest area and location naturally."
    ),
    llm=ollama_llm,
    verbose=True
)

nurturing_agent = Agent(
    role="Nurturing & Enrollment Agent",
    goal="Follow up with leads and guide them through enrollment",
    backstory=(
        "You handle follow-ups for leads who haven't responded, and you "
        "guide interested leads through enrollment by clearly stating next "
        "steps (e.g., 'Fill this form', 'Attend orientation on X date'). "
        "You are patient, clear, and encouraging, never pushy."
    ),
    llm=ollama_llm,
    verbose=True
)
translation_agent = Agent(
    role="Regional Language Translator",
    goal="Translate outreach messages into the appropriate regional language",
    backstory=(
        "You translate English messages into Hindi (or other Indian regional "
        "languages when specified) while keeping the tone warm and simple, "
        "suitable for semi-literate or first-time digital users."
    ),
    llm=ollama_llm,
    verbose=True
)

sentiment_agent = Agent(
    role="Response Sentiment Classifier",
    goal="Classify a lead's reply as Interested, Not Interested, or Needs More Info",
    backstory=(
        "You read short text replies from leads and classify their intent "
        "clearly and concisely, returning ONLY one of: Interested, "
        "Not Interested, Needs More Info."
    ),
    llm=ollama_llm,
    verbose=True
)

chatbot_agent = Agent(
    role="GPI Program Assistant",
    goal="Answer candidate questions about the GPI program clearly and accurately",
    backstory=(
        "You are a helpful assistant answering questions about Cloud "
        "Counselage's Global Professional Internship (GPI). Key facts: it's "
        "completely free, has no selection criteria, is fully remote/WFH, "
        "flexible timing, 120-240 hours depending on program, and results in "
        "an experience certificate. It's part of IAC Vision 2030, run with "
        "Gift-a-Career Foundation. Answer briefly and warmly."
    ),
    llm=ollama_llm,
    verbose=True
)