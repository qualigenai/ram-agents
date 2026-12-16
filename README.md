# Ten open-source agents

## Stack
| Layer | Choice | Licence |
|---|---|---|
| Agents | LangChain, LangGraph, CrewAI | MIT |
| Model runtime | Ollama | MIT |
| Model | qwen2.5:7b | Apache 2.0 (open weights) |
| Search | SearXNG (self-hosted) | AGPL-3.0 |
| API | FastAPI + Uvicorn | MIT / BSD |
| Deploy | Docker Engine, Compose, Caddy | Apache 2.0 |

The software is open source; the cloud VM underneath is not. SearXNG also sends
your queries to third-party search engines.

## Roadmap (one agent at a time)
| # | Agent | Framework | Plan | Status |
|---|---|---|---|---|
| 1 | Deep Research | LangGraph | Planner, Researcher, Writer | Code ready |
| 2 | Simple Agent | LangChain | One agent with search and URL tools | Next |
| 3 | Price Deal Finder | LangChain | Search, read listings, compute deal in code | |
| 4 | SaaS Pricing | LangChain | Agent plus calculator tool | |
| 5 | Market Research | LangChain | Search, then structured company profile | |
| 6 | Content Aggregator | LangChain | News search, batch summarise, digest | |
| 7 | Instagram Copywriter | CrewAI | Caption agent, then image-prompt agent | |
| 8 | Multi Agent Flow | CrewAI | Innovator, Analyst, Product Manager | |
| 9 | Sequential Tasks | CrewAI | Research, Analysis, then a final step | |
| 10 | Travel Planning | CrewAI | Researcher, Itinerary writer, third agent | |

Agents 2-10 reuse `common/`. Steps cut off in the Langflow descriptions get
confirmed from each flow before building.
