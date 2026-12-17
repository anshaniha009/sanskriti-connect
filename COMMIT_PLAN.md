# 20-Commit Plan (GitHub)

Make each commit a real, small change. Suggested order:

| # | Commit message | What to do |
|---|----------------|------------|
| 1 | Initial commit: add project README skeleton | Create repo, add README title + tagline |
| 2 | Add .gitignore and .env.example | Protect API keys |
| 3 | Add requirements.txt | List dependencies |
| 4 | Add basic Streamlit page layout | Title, tagline, empty chat |
| 5 | Add session-state chat history | Store and display messages |
| 6 | Add llm.py with OpenAI support | Basic chat completion |
| 7 | Add Gemini support to llm.py | Provider switch |
| 8 | Add prompts.py with base system prompt | Persona and rules |
| 9 | Add cultural career domain knowledge | CAREER_FIELDS dictionary |
| 10 | Add sidebar user profile (interests, education) | Personalisation |
| 11 | Inject user profile into system prompt | build_system_prompt() |
| 12 | Add quick-start prompt buttons | Better UX |
| 13 | Add error handling for API failures | try/except with message |
| 14 | Add clear chat and save chat buttons | Sidebar utilities |
| 15 | Add multi-language reply option (Hindi/Hinglish) | Language selector |
| 16 | Add disclaimer and out-of-domain handling | Safety and scope |
| 17 | Add sample_queries.md with test queries | Testing |
| 18 | Add screenshots of working chatbot | docs/ folder |
| 19 | Improve README: setup, usage, architecture | Documentation |
| 20 | Final polish: refactor, comments, version tag v1.0 | Cleanup |

## Commands for each commit
```bash
git add <files>
git commit -m "message"
git push origin main
```

Tip: build the project in this order (rather than adding everything at once), so every commit
reflects genuine progress.
