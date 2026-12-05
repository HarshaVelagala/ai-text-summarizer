# AI Text Summarizer

This repository currently contains a Streamlit application (not a FastAPI/React app).

## Run locally

From `ai-summarizer-streamlit/ai-summarizer-streamlit`:

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

For Gemini AI features, create `.streamlit/secrets.toml` beside `app.py`:

```toml
GEMINI_API_KEY = "your-google-ai-studio-key"
```

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey)
using a project eligible for the free tier. Do not link a billing account if you
want to avoid charges. Keep the key private and do not commit `secrets.toml`.
Alternatively, set `GEMINI_API_KEY` in the environment before launching Streamlit.

The app uses only `gemini-3.6-flash` and the standard Gemini `generateContent`
endpoint. It does not call OpenAI, select a paid model, or switch providers.
When Gemini reports a quota/rate limit, the app displays an error; wait for the
quota to reset. Free-tier eligibility and limits are controlled by Google and
can change. Gemini's free-tier terms may allow submitted content to be used to
improve Google's products; avoid submitting sensitive text.

The summarizer accepts 10 to 50,000 characters. Short Summary and Key Takeaways
use Gemini and the complete submitted text. Reading-time estimates use 200 words
per minute.

## Run tests

```powershell
python -m unittest test_app_helpers.py
```