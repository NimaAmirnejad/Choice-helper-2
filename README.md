# MindMatch — Find the platform that gets you

MindMatch is a Streamlit web app that matches your personality to the social platform that fits it best. Answer 15 statements based on the Big Five personality model (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism), get your trait profile on an interactive radar chart, and see which of 8 popular platforms (TikTok, LinkedIn, YouTube, Instagram, X, Reddit, Pinterest, Facebook) is your best match — complete with a playful archetype like "The Goal-Getter" or "The Empath".

## How it works

1. Each answer is scored 1-5; reverse-worded questions are flipped (`6 - answer`).
2. Per-trait averages are scaled to a 0-100 profile.
3. Your profile is compared to every platform profile with Euclidean distance, and results are ranked from best to worst match. Match percentages are a normalized display heuristic (`similarity_percent` in `scoring.py`).
4. Your two strongest traits map to a personality archetype (pair order is canonicalized by OCEAN order, so a top-E/second-O user correctly gets "The Show Stopper").

Optional: an "AI insights" section sends only your trait scores (not your raw answers) to Google Gemini for a short written explanation of your top match.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Gemini API key (optional)

The AI insights section needs a Gemini key. Do NOT hardcode it in `app.py`.

Create `.streamlit/secrets.toml` (already gitignored):

```toml
GEMINI_API_KEY = "your-key-here"
```

or export it as an environment variable:

```bash
export GEMINI_API_KEY="your-key-here"   # Windows: set GEMINI_API_KEY=...
```

Get a free key at https://aistudio.google.com/apikey — and if a key was ever committed to git anywhere, revoke and rotate it first, because it stays in the git history forever.

## Project structure

- `data.py` — the 15 questions and the 8 platform trait profiles
- `scoring.py` — answer scoring, ranking, archetypes, similarity helper
- `app.py` — Streamlit UI (questions, charts, results, AI insights)
- `custom.css` — the dark glassy theme
- `.streamlit/config.toml` — Streamlit theme settings

## Related repo

`Choice-helper-1` is the first Streamlit prototype this app grew out of; it is kept for history only.
