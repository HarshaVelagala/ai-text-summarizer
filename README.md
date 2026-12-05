# 🚀 AI Text Summarizer

An AI-powered text summarization web application built using **Python, Streamlit, Google Gemini API, and MongoDB**.

It helps users quickly understand lengthy articles, research papers, reports, and documents by generating concise summaries and meaningful insights.

## 🌐 Live Demo

**[Try AI Text Summarizer](https://ai-text-summarizer-iytaf4m2xp6wvc8zadzmbx.streamlit.app)**

## ✨ Features

- **AI Summarization:** Generate short and detailed summaries using Google Gemini.
- **Key Takeaways:** Extract important points from lengthy text.
- **Bullet Points:** Convert large paragraphs into easy-to-understand points.
- **Plagiarism Checking:** Access the application's plagiarism-checking feature.
- **Summary History:** Store and view previous summaries using MongoDB.
- **Download Summary:** Download generated summaries as `.txt` files.
- **Responsive UI:** Clean and user-friendly Streamlit interface.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic |
| Streamlit | Web application |
| Google Gemini API | AI summarization |
| MongoDB | Summary history |
| Pytest / unittest | Testing |

## 📂 Project Structure

```text
ai-text-summarizer/
│
├── ai-summarizer-streamlit/
│   └── ai-summarizer-streamlit/
│       ├── app.py
│       ├── app_helpers.py
│       ├── requirements.txt
│       ├── test_app_helpers.py
│       └── .streamlit/
│           └── secrets.toml
│
├── README.md
└── .gitignore
```

## 💻 Run Locally

Clone the repository:

```bash
git clone https://github.com/HarshaVelagala/ai-text-summarizer.git
```

Navigate to the application directory:

```bash
cd ai-summarizer-streamlit/ai-summarizer-streamlit
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the application:

```bash
streamlit run app.py
```

## 🔑 API Configuration

Create a `.streamlit/secrets.toml` file in the application directory.

Add your credentials:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
MONGODB_URL = "your-mongodb-connection-string"
MONGODB_DB = "ai_summarizer"
```

Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Security:** Never upload API keys, database credentials, or `secrets.toml` to GitHub. Configure credentials through Streamlit Community Cloud Secrets when deploying.

MongoDB configuration is optional. Database-backed history requires a valid MongoDB connection.

## ☁️ Deployment

This application is deployed using **Streamlit Community Cloud**.

[![Open Application](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)](https://ai-text-summarizer-iytaf4m2xp6wvc8zadzmbx.streamlit.app)

## 🧪 Run Tests

From the application directory:

```bash
python -m unittest test_app_helpers.py
```

The automated tests cover request construction, response parsing, input validation, summary validation, and summary statistics. They do not verify live Gemini API responses.

## 👨‍💻 Author

**Harsha Velagala**

- GitHub: [HarshaVelagala](https://github.com/HarshaVelagala)
- Project: [AI Text Summarizer](https://github.com/HarshaVelagala/ai-text-summarizer)

---

⭐ If you find this project useful, consider giving it a star!
