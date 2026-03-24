# AI Content Curator

A personal AI-powered content discovery and learning platform. Get curated video and article recommendations, generate structured learning paths, and manage your content queue — all powered by a local LLM.

## Features

- **AI Chat** — Natural language interface to discover content. Ask for recommendations, build learning paths, or just chat.
- **Content Search** — Searches YouTube and NewsAPI for relevant videos and articles based on your query.
- **Learning Paths** — Generate structured multi-day learning roadmaps on any topic.
- **Personal Queue** — Save content to your "Up Queue" playlist for later consumption.
- **Mood Slider** — Adjust between "Deep Theory" (long-form, academic) and "Quick Hacks" (short, practical).
- **Profile & Interests** — Set your interests to personalize all AI recommendations.
- **Summarization** — Get AI-generated summaries of any content item.
- **Voice Input** — Use your microphone to speak your requests.
- **Stop Generation** — Cancel AI responses mid-stream.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + Vite + Tailwind CSS |
| Backend | FastAPI (Python) |
| AI/LLM | Ollama (local, phi3.5) |
| Embeddings | SentenceTransformers (all-MiniLM-L6-v2) |
| Vector DB | Qdrant |
| Content APIs | YouTube Data API v3, NewsAPI |

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Docker** (for Qdrant)
- **Ollama** installed and running (`ollama serve`)

## Setup

### 1. Clone & Configure

```bash
git clone <your-repo-url>
cd ai-content-curator
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start Infrastructure

```bash
docker compose up -d   # Starts Qdrant vector database
ollama pull phi3.5     # Download the LLM model
```

### 3. Backend

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate  # Windows
# source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8001
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 5. Open

Navigate to **http://localhost:5173**

## Usage

| Action | How |
|--------|-----|
| Search content | Type "Recommend videos on [topic]" |
| Learning path | Type "Build a 7-day path on [topic]" |
| Add to queue | Click **Queue** on any content card |
| Adjust mood | Drag the slider: Deep Theory ↔ Quick Hacks |
| Stop AI | Click the red **Stop** button during generation |
| Set interests | Go to **Profile** → enter topics → **Save** |

## Project Structure

```
ai-content-curator/
├── backend/
│   ├── main.py              # FastAPI app entry
│   ├── config.py             # Settings & env loading
│   ├── routers/              # API endpoints
│   │   ├── chat.py
│   │   ├── content.py
│   │   ├── playlist.py
│   │   ├── learning_path.py
│   │   ├── profile.py
│   │   └── voice.py
│   └── services/             # Business logic
│       ├── ollama_service.py
│       ├── curator_service.py
│       ├── youtube_service.py
│       ├── article_service.py
│       ├── playlist_service.py
│       ├── learning_path_service.py
│       └── vector_service.py
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── api/client.js
│       ├── hooks/
│       ├── components/
│       ├── pages/
│       └── store/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## License

MIT
