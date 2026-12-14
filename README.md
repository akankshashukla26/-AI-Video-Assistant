# 🎥 AI Video Assistant

An AI-powered application that transforms YouTube videos into meaningful summaries and structured insights using Artificial Intelligence and Large Language Models (LLMs).

## 🚀 Overview

AI Video Assistant helps users understand lengthy YouTube videos without watching the entire content. It processes video audio, converts speech into text, and generates concise summaries along with important insights.

The application combines speech recognition and LLM-based processing to make video content easier to understand and consume.

## ✨ Features

- **YouTube Video Processing:** Accepts YouTube video URLs as input.
- **Audio Extraction:** Extracts audio using yt-dlp and FFmpeg.
- **Speech Recognition:** Converts audio into text using OpenAI Whisper.
- **AI-Powered Summarization:** Generates meaningful video summaries using Google Gemini.
- **Actionable Insights:** Extracts actionable items, decisions, and questions from video content.
- **Interactive Interface:** Provides a user-friendly interface built with Streamlit.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | User interface |
| OpenAI Whisper | Speech-to-text transcription |
| Google Gemini API | AI-based summarization |
| LangChain | LLM integration |
| yt-dlp | YouTube video processing |
| FFmpeg | Audio processing |

## ⚙️ How It Works

1. User enters a YouTube video URL.
2. The application extracts audio from the video.
3. Whisper converts the extracted audio into text.
4. The transcript is processed using Google Gemini.
5. The application generates a summary and structured insights.
6. Users can review actionable items, decisions, and questions.

## 📂 Project Structure

```text
AI-Video-Assistant/
│
├── core/
│   ├── extractor.py
│   ├── rag_engine.py
│   ├── sammarize.py
│   ├── transcriber.py
│   └── vector_store.py
│
├── utils/
│   ├── audio_processor.py
│   ├── main.py
│   └── test.py
│
├── app.py
├── Requirements.txt
├── pyproject.toml
├── uv.lock
└── README.md
```

## 💻 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/akankshashukla26/-AI-Video-Assistant.git
```

### 2. Navigate to the Project Directory

```bash
cd -AI-Video-Assistant
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r Requirements.txt
```

### 5. Configure API Credentials

Create a `.env` file in the project root directory and add your Google Gemini API key using the environment variable name expected by the application.

**Important:** Never upload API keys or `.env` files to GitHub.

### 6. Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal to access the application.

## 🔮 Future Enhancements

- Hindi and Hinglish video processing improvements.
- Timestamp-based summaries.
- PDF summary generation and download.
- Enhanced user experience and interface.
- Cloud deployment.
- Improved error handling and testing.

## 👩‍💻 Author

**Akanksha Shukla**

B.Tech – Information Technology

GitHub: [akankshashukla26](https://github.com/akankshashukla26)

---

⭐ If you find this project interesting, consider giving the repository a star!
