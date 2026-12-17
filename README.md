# 🪔 Sanskriti Connect

**Connecting Cultural Passions with Career Possibilities**

Sanskriti Connect is an AI-powered career guidance chatbot for students and early-career
people who love culture, heritage, arts and creative fields. It gives personalised, practical
guidance on careers in classical and folk arts, crafts, museums and archaeology, Sanskrit and
literature, film and media, culture management and design.

## Objective
Make career opportunities in cultural and creative fields more accessible through personalised
AI guidance.

## Features
- Domain-customised chatbot (custom system prompt + built-in knowledge of 8 cultural career areas)
- Personalisation via sidebar profile: interests, education level, location, reply language
- Works with **OpenAI** or **Gemini** (switch in the sidebar)
- Quick-start question buttons, chat history, clear chat and download transcript
- Scope control: politely redirects out-of-domain questions
- Honest guidance: flags uncertain facts and asks users to verify on official sites

## Tech stack
Python, Streamlit, OpenAI API, Google Gemini API, python-dotenv

## Project structure
```
app.py            Streamlit UI and chat loop
llm.py            Provider wrapper (OpenAI / Gemini)
prompts.py        System prompt + cultural career domain knowledge
sample_queries.md 25 test queries
COMMIT_PLAN.md    20-commit plan
```

## Setup
```bash
git clone <your-repo-url>
cd sanskriti-connect
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then add your API key(s)
streamlit run app.py
```

## How it works
1. The user fills in their profile in the sidebar and asks a question.
2. `prompts.build_system_prompt()` combines the persona, domain knowledge and profile.
3. `llm.get_reply()` sends the system prompt plus recent chat history to OpenAI or Gemini.
4. The answer is shown in the chat and stored in session state.

## Limitations
- Answers come from a general-purpose LLM and may be outdated or wrong; verify fees, dates and
  eligibility on official websites.
- Not a replacement for a human career counsellor.

## Future scope
- Retrieval (RAG) over verified scholarship and institution data
- More regional languages
- Portfolio and resume feedback
- Mentor and opportunity listings
