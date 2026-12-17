# Sanskriti Connect - Phase 2 (no AI API)

Rule-based knowledge agent: regex intent recognition, facts + rules (`kb_facts.py`, `kb_rules.py`),
own `unify` / `forward_chain` / `backward_chain` (`inference.py`), memory, follow-up questions and "Why?".
No AI API or model is used; it works with the internet off.

## Run
```bash
cd phase2
pip install -r requirements.txt
streamlit run app.py          # web UI
python run_queries.py         # 10 test queries with timings
```

## Files
- `chatbot.py`  intents, memory, follow-ups, Why?
- `inference.py` unify, forward/backward chaining
- `kb_facts.py`, `kb_rules.py` knowledge base
- `app.py` Streamlit UI
