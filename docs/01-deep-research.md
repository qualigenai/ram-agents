# Agent 1: Deep Research

## Business requirement
Turn one research question into a short report with traceable sources.
Users: consultants, analysts, founders.

**Acceptance:** every report has a Summary, Key Findings, Open Questions and a
source list. With no sources, the agent says so instead of answering from memory.

## Architecture
```mermaid
flowchart LR
  U[Question] --> P[Planner: 3 queries]
  P --> R[Researcher: search, read, take notes]
  R -->|notes found| W[Writer: cited report]
  R -->|nothing| N[No-results message]
  R <--> S[SearXNG + web pages]
```
The nodes call tools in a fixed order. The model writes queries, notes and the
report but does not choose tools, which is more predictable on a 7B model.

## Domain knowledge
- Query decomposition: splitting a question into searchable parts
- Grounding and citation: claims come from fetched text
- Prompt injection: web pages are untrusted input
- Evaluation: does each cited source support its claim?

## Files
| File | Purpose |
|---|---|
| `common/llm.py` | Ollama model settings |
| `common/tools.py` | SearXNG search and page reader |
| `agents/deep_research/graph.py` | LangGraph workflow and CLI |
| `agents/deep_research/api.py` | HTTP API with API key |
| `tests/test_deep_research.py` | Offline tests with a fake model |

## Run locally (Windows PowerShell)
Needs Python 3.12, Docker Desktop and Ollama running.

```powershell
cd ram-agents
ollama pull qwen2.5:7b
docker compose up -d searxng
curl.exe "http://localhost:8888/search?q=test&format=json"   # must return JSON

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest -q                                          # 3 passed
python -m agents.deep_research.graph "How are AI agents evaluated in 2026?"
```

API:
```powershell
$env:API_KEY = "local-test-key"
uvicorn agents.deep_research.api:app --port 8000
```
Open http://localhost:8000/docs and send the same key in `x-api-key`.

## Deploy to a cloud VM
Example: Oracle Cloud Always Free Ampere A1, Ubuntu. The free limit is now
2 OCPUs and 12 GB. Capacity is not always available. Any Ubuntu VM with 8 GB+
RAM also works. Expect CPU-only runs to be slow (likely several minutes).

1. Create the VM. Open TCP 80 and 443 in the cloud security list and in the VM
   firewall.
2. Point a DNS A record (for example a subdomain) at the VM's public IP.
3. Install Docker Engine and the Compose plugin from docs.docker.com.
4. Copy the project to the VM (git clone), then:

```bash
cd ram-agents
cp .env.example .env
nano .env    # set DOMAIN, and API_KEY / SEARXNG_SECRET (openssl rand -hex 32)
docker compose --profile cloud up -d --build
docker compose exec ollama ollama pull qwen2.5:7b
```

5. Verify:
```bash
curl https://YOUR_DOMAIN/health
curl -X POST https://YOUR_DOMAIN/research \
  -H "content-type: application/json" -H "x-api-key: YOUR_KEY" \
  -d '{"question":"How are AI agents evaluated?"}'
```

## Troubleshooting
| Symptom | Fix |
|---|---|
| Search returns 403 | `json` is missing from `searxng/settings.yml`; restart SearXNG |
| Connection refused on 11434 | Start Ollama |
| "No sources found" | Check `docker compose logs searxng`; upstream engines may be blocking |
| Very slow | Use a bigger or GPU machine |

## Known limits
- A request stays open for the whole run; a job queue is the next improvement.
- The address check does not stop DNS rebinding. Do not run this beside
  sensitive internal services.
- Citations are model-written. Spot-check them before publishing a report.
