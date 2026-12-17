"""Thin wrapper so the app can talk to several AI providers with the same call.

Providers: Groq (free), Gemini, OpenAI, and an Offline demo that needs no key.
"""
import os
import time

from prompts import CAREER_FIELDS

DEFAULT_MODELS = {
    "Groq": "llama-3.3-70b-versatile",
    "Gemini": "gemini-3.8-flash",
    "OpenAI": "gpt-4o-mini",
    "Offline demo": "rule-based",
}
ENV_KEYS = {"Groq": "GROQ_API_KEY", "Gemini": "GEMINI_API_KEY", "OpenAI": "OPENAI_API_KEY"}

TIMEOUT_SECONDS = 60
RETRIES = 3

# keyword -> field name (used by the offline demo)
KEYWORDS = {
    "Classical & Folk Performing Arts": ["music", "singer", "sing", "dance", "kathak", "bharatanatyam",
                                         "odissi", "tabla", "sitar", "veena", "folk", "classical", "perform"],
    "Visual Arts & Crafts": ["paint", "madhubani", "warli", "art", "craft", "sculpt", "artisan", "illustrat"],
    "Heritage, Museums & Archaeology": ["museum", "curator", "archaeolog", "heritage", "conserv", "history", "archiv"],
    "Literature, Languages & Sanskrit Studies": ["sanskrit", "manuscript", "translat", "literature", "poet",
                                                 "author", "writer", "language", "linguist"],
    "Film, Media & Digital Content": ["film", "documentary", "youtube", "instagram", "content", "podcast", "video"],
    "Culture Management & Entrepreneurship": ["festival", "event", "manage", "entrepreneur", "organise", "organize"],
    "Fashion, Textile & Design": ["fashion", "textile", "handloom", "design", "jewel", "costume", "ethnic"],
    "Culinary & Cultural Experiences": ["food", "chef", "cuisine", "culinary", "tourism", "walk"],
}
CREATIVE_WORDS = ["career", "job", "scholarship", "course", "degree", "art", "culture", "cultural", "creative"]


def _offline_reply(messages):
    """Rule-based answer built from the CAREER_FIELDS knowledge (no AI, no internet)."""
    q = messages[-1]["content"].lower()
    matched = [f for f, words in KEYWORDS.items() if any(w in q for w in words)]
    if not matched:
        if any(w in q for w in CREATIVE_WORDS):
            matched = list(CAREER_FIELDS)[:3]
            intro = "Here are some popular cultural and creative career areas to explore:\n"
        else:
            return ("I focus on careers in culture, heritage, arts and creative fields. "
                    "Try asking about music, dance, art, museums, Sanskrit, film, design or festivals.")
    else:
        intro = "Here are career options based on your interest:\n"
    out = [intro]
    for f in matched[:2]:
        info = CAREER_FIELDS[f]
        out.append(f"### {f}")
        out.append("**Possible roles:** " + ", ".join(info["examples"]))
        out.append("**How to get started:** " + info["paths"])
        out.append("")
    out.append("**Honest note:** these fields can be competitive and income may start low, so build a "
               "portfolio, keep a backup skill, and verify fees, dates and eligibility on official websites.")
    out.append("\n**Next step:** which of these roles interests you most? Tell me and I'll suggest a "
               "6-month plan.")
    out.append("\n_(Offline demo mode: answer built from the app's built-in knowledge, not a live AI.)_")
    return "\n".join(out)


def _openai_compatible(key, model, system_prompt, messages, temperature, base_url=None):
    from openai import OpenAI

    client = OpenAI(api_key=key, base_url=base_url, timeout=TIMEOUT_SECONDS)
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[{"role": "system", "content": system_prompt}] + messages,
    )
    return response.choices[0].message.content


def get_reply(provider, messages, system_prompt, api_key=None, model=None, temperature=0.7):
    """messages: list of {"role": "user"|"assistant", "content": str}"""
    model = model or DEFAULT_MODELS[provider]

    if provider == "Offline demo":
        return _offline_reply(messages)

    key = api_key or os.getenv(ENV_KEYS.get(provider, ""))
    if provider in ENV_KEYS and (not key or key.startswith("your_")):
        raise ValueError(f"Missing {provider} API key. Add it to .env or paste it in the sidebar, "
                         f"or choose 'Offline demo'.")

    if provider == "Groq":
        return _openai_compatible(key, model, system_prompt, messages, temperature,
                                  base_url="https://api.groq.com/openai/v1")

    if provider == "OpenAI":
        return _openai_compatible(key, model, system_prompt, messages, temperature)

    if provider == "Gemini":
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=key,
            http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000),
        )
        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part(text=m["content"])],
            )
            for m in messages
        ]
        last_error = None
        for attempt in range(RETRIES):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt, temperature=temperature
                    ),
                )
                return response.text
            except Exception as e:
                last_error = e
                text = str(e)
                if "503" in text or "UNAVAILABLE" in text or "timed out" in text.lower():
                    time.sleep(2 * (attempt + 1))
                    continue
                raise
        raise last_error

    raise ValueError(f"Unknown provider: {provider}")
