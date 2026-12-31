# AI Agent Series

Build a personal AI agent step by step with FastAPI, Postgres and Docker. It runs on your own machine with [Ollama](https://ollama.com), so you don't need an API key.

This is the code for the [fromgiovanni](https://www.youtube.com/@fromgiovanni) YouTube series. Each folder holds the finished code for one episode and runs on its own.

## Episodes

| # | Episode                                     | Code                       | Video        |
| - | ------------------------------------------- | -------------------------- | ------------ |
| 1 | Build an AI Agent That Remembers You        | [`agent-ep01`](agent-ep01) | [VIDEO LINK] |
| 2 | Build an AI Agent That Actually Does Things | Coming soon                | Coming soon  |

To follow along with an episode, start from the previous episode's folder.

## What you need

- [Docker Desktop](https://docs.docker.com/desktop/)
- [Ollama](https://ollama.com/download)
- [Git](https://git-scm.com/downloads), or use **Code → Download ZIP** on this page
- About 20 GB of free disk space
- 16 GB of memory is comfortable. With 8 GB, use the [smaller model](#use-a-smaller-model).

You don't need to install Python or Postgres. Docker takes care of both.

## Quick start: episode 1

Open Docker Desktop and Ollama first.

**1. Download the model** (5.2 GB, once)

```bash
ollama pull qwen3
```

**2. Get the code**

```bash
git clone https://github.com/twgpublic/ai-agent-series.git
cd ai-agent-series/agent-ep01
```

**3. Start the app**

```bash
docker compose up --build
```

Wait for `Application startup complete`.

**4. Tell it who you are**

Open http://localhost:8000/docs, choose **POST /chat**, click **Try it out**, and send:

```json
{
  "session_id": "one",
  "message": "My name is Sam and I'm a software engineer."
}
```

The first reply can be slow while the model loads.

**5. Test its memory**

Stop the app with `Ctrl-C`, then restart it:

```bash
docker compose down
docker compose up -d
```

Wait a few seconds, then open http://localhost:8000/docs again and ask in a new session:

```json
{ "session_id": "two", "message": "Who am I?" }
```

It should still know you.

## How it works

```mermaid
flowchart LR
    You -->|message| API[FastAPI agent loop]
    API <-->|messages and facts| DB[(Postgres)]
    API <-->|prompt, tools, replies| LLM[Ollama: qwen3]
```

1. The API loads saved facts and recent messages from Postgres.
2. It sends them to the model with your new message and the tools it can use.
3. If the model asks for a tool, the API runs it and sends back the result.
4. When the model has no more tool requests, its reply comes back to you.

The loop stops after five rounds of tool calls. If it hits that limit you get
"I got stuck. Try asking another way." instead of a reply.

| File                 | What it does                            |
| -------------------- | --------------------------------------- |
| `app/main.py`        | The `/chat` endpoint                    |
| `app/agent.py`       | The agent loop and the `save_fact` tool |
| `app/db.py`          | The `messages` and `facts` tables       |
| `docker-compose.yml` | Runs the API and Postgres               |

## Useful commands

Run these from the episode's folder.

| Task                         | Command                                                         |
| ---------------------------- | --------------------------------------------------------------- |
| See what it remembers        | `docker compose exec db psql -U agent -c "select * from facts"` |
| Read the API logs            | `docker compose logs api`                                       |
| Stop the app                 | `docker compose down`                                           |
| Stop it and erase its memory | `docker compose down -v`                                        |

Every episode uses ports 8000 and 5433, so stop one before you start another.

## Use a smaller model

```bash
ollama pull qwen3:4b
```

In `docker-compose.yml`, change `MODEL: qwen3` to `MODEL: qwen3:4b`, then run `docker compose up -d`. It uses less memory but may save facts less reliably.

## Troubleshooting

| Problem                                                    | Fix                                                                                                                                      |
| ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `command not found` for `docker` or `ollama`               | Install the app, open it, then open a new terminal.                                                                                      |
| Docker says `connection refused` or can't reach the daemon | Quit Docker Desktop, open it again, and wait until it's running.                                                                         |
| `Internal Server Error`                                    | Run `docker compose logs api`. A connection error usually means Ollama isn't open.                                                       |
| `model not found`                                          | Run `ollama pull qwen3`.                                                                                                                 |
| It doesn't remember a fact                                 | Say it directly: "Please remember that my name is Sam." The model doesn't always choose to save.                                         |
| Port 8000 is in use                                        | Change `127.0.0.1:8000:8000` to `127.0.0.1:8001:8000` in `docker-compose.yml`, then use port 8001.                                       |
| Linux: the API can't reach Ollama                          | Stop Ollama, then start it with `OLLAMA_HOST=0.0.0.0 ollama serve`. This opens it to your network, so keep port 11434 behind a firewall. |

## Before you use this for real

This code is for learning. It has no login, everyone who uses it shares one memory, and the database password is a placeholder. Keep it on your own machine.

## Questions

Leave a comment on the episode's video or [open an issue](https://github.com/twgpublic/ai-agent-series/issues).
