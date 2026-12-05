# AI Text Summarizer

A Streamlit application that uses Google's Gemini API to generate summaries, detailed breakdowns, bullet points, and key takeaways. It also includes plagiarism-checking and history features.

## Run locally

Open a terminal in `ai-summarizer-streamlit/ai-summarizer-streamlit`:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Configure Gemini

Create `.streamlit/secrets.toml` in the same directory as `app.py`:

```toml
GEMINI_API_KEY = "your-google-ai-studio-key"
MONGODB_URL = "your-mongodb-connection-string"
MONGODB_DB = "ai_summarizer"
```

The MongoDB entries are optional; persistent history requires a working MongoDB connection. Keep this file private. It is excluded by `.gitignore`.

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey). Check the current model's free-tier availability and quota in Google's documentation. The app uses the Gemini API directly; it does not use OpenAI or intentionally switch to mock summaries when the Gemini key is missing.

## Deploy on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Sign in with GitHub and choose this public repository.
3. Select branch `main`.
4. Set the **Main file path** to:
   `ai-summarizer-streamlit/ai-summarizer-streamlit/app.py`
5. In the app's **Settings → Secrets**, add the same TOML values shown above. Add `GEMINI_API_KEY` at minimum. Add `MONGODB_URL` and `MONGODB_DB` only if you want database-backed history.
6. Save and let Streamlit build the app.

Never commit API keys, MongoDB credentials, or `.streamlit/secrets.toml` to this public repository. Configure secrets in Streamlit Community Cloud instead. If the Gemini key is missing or its quota is exhausted, real AI summaries will not be available.

## Run tests

From the application directory:

```bash
python -m unittest test_app_helpers.py
```

The automated tests validate request construction, response parsing, input checks, summary validation, and summary statistics. They do not make live Gemini API calls.
