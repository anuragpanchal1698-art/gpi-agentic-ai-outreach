from crewai import Task
from agents import outreach_agent, nurturing_agent, translation_agent, sentiment_agent, chatbot_agent


def calculate_priority(lead):
    """
    Rule-based priority scoring (0-100).
    Everyone is eligible (GPI has no selection criteria) —
    this decides WHO gets contacted first, based on signals
    that genuinely indicate being underserved or digitally
    semi-literate, per IAC Vision 2030's stated goals.

    Deliberately excludes income/rural-urban labels alone,
    since those are weak/inconsistent proxies for "underserved."
    """
    score = 40  # baseline
    reasons = []

    first_gen = str(lead.get("first_gen_learner", "No")).strip().lower()
    digital_access = str(lead.get("digital_access", "High")).strip().lower()
    language_pref = str(lead.get("language_preference", "English")).strip().lower()
    employment = str(lead.get("employment_status", "")).strip().lower()

    if first_gen == "yes":
        score += 25
        reasons.append("first-generation learner")

    if digital_access == "low":
        score += 20
        reasons.append("low digital access")
    elif digital_access == "medium":
        score += 10
        reasons.append("moderate digital access")

    if language_pref == "regional":
        score += 10
        reasons.append("prefers regional language support")

    if employment == "unemployed":
        score += 15
        reasons.append("currently unemployed")
    elif employment == "final-year student":
        score += 10
        reasons.append("final-year student nearing job search")
    elif employment == "student":
        score += 5
        reasons.append("currently a student")

    score = min(score, 100)

    if score >= 75:
        tier = "High Priority"
    elif score >= 50:
        tier = "Medium Priority"
    else:
        tier = "Low Priority"

    reason_text = f"Score: {score}/100 ({tier})"
    if reasons:
        reason_text += " — factors: " + ", ".join(reasons)

    return score, tier, reason_text


def build_outreach_task(lead):
    return Task(
        description=(
            f"Write a short personalized outreach message (2-4 sentences) to "
            f"{lead['name']} from {lead['location']}, inviting them to join "
            f"Cloud Counselage's Global Professional Internship (GPI) under "
            f"IAC Vision 2030, tailored to their interest in {lead['interest_area']}. "
            f"Mention it's a free, no-selection-criteria opportunity open to "
            f"students, freshers, and professionals. Keep it warm and simple."
        ),
        expected_output="A short personalized outreach message.",
        agent=outreach_agent
    )


def build_nurturing_task(lead, responded):
    if responded:
        description = (
            f"{lead['name']} has shown interest in joining. Write a short "
            f"message guiding them through next steps: fill the enrollment "
            f"form and attend the orientation session. Keep it clear and "
            f"encouraging."
        )
    else:
        description = (
            f"{lead['name']} has not responded yet to the outreach message. "
            f"Write a brief, friendly follow-up reminder message encouraging "
            f"them to respond, without sounding pushy."
        )
    return Task(
        description=description,
        expected_output="A short follow-up or enrollment-guidance message.",
        agent=nurturing_agent
    )


def build_translation_task(message, language="Hindi"):
    return Task(
        description=(
            f"Translate the following message into {language}, keeping it "
            f"warm, simple, and easy to understand for someone with limited "
            f"formal education:\n\n{message}"
        ),
        expected_output=f"The message translated into {language}.",
        agent=translation_agent
    )


def build_sentiment_task(reply_text):
    return Task(
        description=(
            f"Classify this reply from a lead: \"{reply_text}\"\n"
            f"Return ONLY one word: Interested, Not Interested, or Needs More Info."
        ),
        expected_output="One of: Interested, Not Interested, Needs More Info.",
        agent=sentiment_agent
    )


def build_chatbot_task(user_question, chat_history=""):
    return Task(
        description=(
            f"Conversation so far:\n{chat_history}\n\n"
            f"Candidate's new question: {user_question}\n"
            f"Answer helpfully and briefly (2-4 sentences)."
        ),
        expected_output="A brief, helpful answer to the candidate's question.",
        agent=chatbot_agent
    )