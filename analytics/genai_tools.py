"""
genai_tools.py - CollabConnect GenAI helpers (Person 4)

Put this file next to dashboard.py.
API key: set ANTHROPIC_API_KEY as an environment variable, or add it to
.streamlit/secrets.toml as  ANTHROPIC_API_KEY = "sk-ant-..."
Never hard-code the key and never commit secrets.toml / .env to GitHub.
"""
import os
import streamlit as st
from datetime import date

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")


# ---------------------------------------------------------------- core call
def get_key():
    """Order: sidebar key (session_state) -> secrets.toml -> env variable."""
    key = ""
    try:
        import streamlit as st
        key = st.session_state.get("api_key") or ""
        if not key:
            key = st.secrets.get("ANTHROPIC_API_KEY", "") or ""
    except Exception:
        pass
    key = key or os.getenv("ANTHROPIC_API_KEY") or ""
    return key.strip()


def call_claude(prompt, system="You are a helpful influencer-marketing assistant.",
                max_tokens=1200):
    """Returns (text, live). live=False means the call failed / no key."""
    key = get_key()
    if not key.startswith("sk-ant-"):
        return None, False
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=key)
        msg = client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in msg.content if b.type == "text"), True
    except Exception as e:
        print("Claude call failed:", e)
        return None, False


# ------------------------------------------------------- campaign generator
def generate_campaign(inputs):
    """inputs: dict with brand, product, niche, goal, budget, n_creators."""
    prompt = f"""Write a short influencer campaign brief.
Brand: {inputs.get('brand')}
Product: {inputs.get('product')}
Creator niche: {inputs.get('niche')}
Goal: {inputs.get('goal')}
Budget: {inputs.get('budget')}
Number of creators: {inputs.get('n_creators')}

Sections: Campaign Title, Objective, Target Audience, Content Ideas (3),
Deliverables, Timeline (4 weeks), Success Metrics. Keep it under 300 words."""
    text, live = call_claude(prompt)
    if live:
        return text, True
    fallback = (
        f"**Campaign: {inputs.get('brand')} x {inputs.get('niche')} creators**\n\n"
        f"**Objective:** {inputs.get('goal')} for {inputs.get('product')}.\n\n"
        f"**Budget:** {inputs.get('budget')} across {inputs.get('n_creators')} creators.\n\n"
        "**Deliverables:** 1 reel + 3 stories per creator.\n\n"
        "**Timeline:** Week 1 briefing, Week 2-3 content, Week 4 reporting.\n\n"
        "**Metrics:** reach, engagement rate, clicks, conversions."
    )
    return fallback, False


# ------------------------------------------------------- caption generator
def generate_captions(inputs):
    """inputs: brand, product, platform, tone, language, count, hashtags(bool)."""
    n = int(inputs.get("count", 3))
    tags = "Add 5 relevant hashtags to each." if inputs.get("hashtags", True) else "No hashtags."
    prompt = f"""Write {n} different {inputs.get('platform')} captions.
Brand: {inputs.get('brand')}
Product: {inputs.get('product')}
Tone: {inputs.get('tone')}
Language: {inputs.get('language')}
{tags}
Number them 1 to {n}. Keep each under 40 words. Output only the captions."""
    text, live = call_claude(prompt, max_tokens=900)
    if live:
        return text, True
    b, p = inputs.get("brand"), inputs.get("product")
    fallback = (
        f"1. Meet {p} from {b}. Your new favourite is here!\n"
        f"2. {b} just dropped {p}. Tried it yet?\n"
        f"3. Make it yours with {p} by {b}. Link in bio."
    )
    return fallback, False


# --------------------------------------------------------- report generator
def _num_col(df, *keywords):
    for c in df.columns:
        if any(k in c.lower() for k in keywords):
            return c
    return None


def generate_report(inputs, creators_df):
    """Returns (markdown_report, live). creators_df = shortlisted creators."""
    df = creators_df.copy()
    f_col = _num_col(df, "follower")
    e_col = _num_col(df, "engagement_rate", "eng_rate", "engagement")
    total_reach = int(df[f_col].sum()) if f_col else None
    avg_er = round(float(df[e_col].mean()), 2) if e_col else None

    budget = inputs.get("budget") or 0
    try:
        per_creator = round(float(budget) / max(len(df), 1), 2)
    except Exception:
        per_creator = "n/a"

    table_cols = list(df.columns[:6])
    head = "| " + " | ".join(map(str, table_cols)) + " |\n"
    head += "|" + "---|" * len(table_cols) + "\n"
    rows = "".join(
        "| " + " | ".join(str(v) for v in r) + " |\n"
        for r in df[table_cols].head(15).values.tolist()
    )

    facts = (
        f"Brand: {inputs.get('brand')}; product: {inputs.get('product')}; "
        f"goal: {inputs.get('goal')}; budget: {budget}; creators: {len(df)}; "
        f"total reach: {total_reach}; avg engagement rate: {avg_er}"
    )
    text, live = call_claude(
        f"Facts: {facts}\nWrite a 120-word executive summary and a 3-bullet "
        "recommendation for this influencer campaign. Mention risks honestly. "
        "Use only the facts given.",
        max_tokens=600,
    )
    if not live:
        text = (
            f"The campaign targets {inputs.get('goal')} with {len(df)} creators "
            f"and an estimated reach of {total_reach}. Review low-engagement "
            "creators before finalising."
        )

    report = f"""# Campaign Report: {inputs.get('brand')} - {inputs.get('product')}
Generated on {date.today().isoformat()}

## Summary
{text}

## Key numbers
- Creators shortlisted: {len(df)}
- Estimated total reach: {total_reach}
- Average engagement rate: {avg_er}
- Budget: {budget} (about {per_creator} per creator)

## Creator shortlist
{head}{rows}
"""
    return report, live