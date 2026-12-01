---
title: Therapist Logical Chat
emoji: 🤖
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# Therapist / Logical Chat

A chatbot that classifies each user message as either **emotional** or **logical** and routes it to a matching agent:

- **Therapist agent:** responds with empathy and focuses on feelings.
- **Logical agent:** responds with direct, fact-based answers.

## Tech stack

- [LangGraph](https://github.com/langchain-ai/langgraph) for the agent workflow (classifier → router → agent)
- [LangChain](https://github.com/langchain-ai/langchain) with Anthropic Claude as the LLM
- [FastAPI](https://fastapi.tiangolo.com/) as the backend API
- [Streamlit](https://streamlit.io/) as the chat frontend

## Project structure

```
.
├── backend/
│   ├── graph.py      # LangGraph workflow and agents
│   └── main.py       # FastAPI endpoints
├── frontend/
│   └── app.py        # Streamlit chat UI
├── Dockerfile
├── start.sh          # starts API and UI in one container
└── requirements.txt
```

## Running locally

1. Create a `.env` file in the project root:

   ```
   ANTHROPIC_API_KEY=your-key-here
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the API (terminal 1):

   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```

4. Start the UI (terminal 2):

   ```bash
   streamlit run frontend/app.py
   ```

Open http://localhost:8501 in your browser.

## Deployment on Hugging Face Spaces

1. Create a new Space and select the **Docker** SDK.
2. Add `ANTHROPIC_API_KEY` under **Settings → Variables and secrets**.
3. Push this repository to the Space.

## API

| Method | Endpoint  | Description                          |
|--------|-----------|--------------------------------------|
| GET    | `/health` | Health check                         |
| POST   | `/chat`   | Send the conversation, get a reply   |

Example request:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Hello"}]}'
```

## Notes

- Conversation history is kept per browser session and sent with each request. The server is stateless.
- Do not commit your `.env` file. It is excluded from the Docker image.