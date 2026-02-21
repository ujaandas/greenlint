# GreenLint — Project Reference

## What This Is
A hackathon project: AI-powered "Green Code Optimizer" that analyzes C++ and Python source code for energy-intensive anti-patterns, estimates energy consumption (kWh, CO₂, €), and suggests AI-powered refactorings with visible chain-of-thought reasoning.

## Stack
| Layer | Choice | Notes |
|-------|--------|-------|
| Backend | FastAPI, Python 3.13, uv | `backend/` directory |
| C++ analysis | libclang (PyPI wheel) | bundles its own .so, no system LLVM needed |
| Python analysis | stdlib `ast` | no extra deps |
| AI | Ollama (local) | abstracted behind `AIProvider` ABC; Claude/OpenAI swap = config change |
| Frontend | React + Vite + TypeScript | `frontend/` directory |
| Persistence | SQLite via aiosqlite | single file, no extra container |
| Carbon data | EU average constants (offline) + optional Electricity Maps API | |

## Target Structure
```
greenlint/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI entrypoint, CORS, routers, startup
│   │   ├── config.py               # pydantic-settings: ollama_base_url, ollama_model,
│   │   │                           #   anthropic_api_key, electricity_maps_api_key, db_path
│   │   ├── api/routes/
│   │   │   ├── analyze.py          # POST /analyze
│   │   │   ├── dashboard.py        # GET /dashboard/summary|history|leaderboard
│   │   │   └── health.py           # GET /health → {"status":"ok"}
│   │   ├── analyzers/
│   │   │   ├── base.py             # BaseAnalyzer ABC, Finding dataclass, AntiPattern/Severity enums
│   │   │   ├── cpp_analyzer.py     # CppAnalyzer — promotes main.py logic
│   │   │   └── python_analyzer.py  # PythonAnalyzer — stdlib ast
│   │   ├── energy/
│   │   │   ├── constants.py        # BASE_JOULES_PER_TICK=0.000495, EXECUTIONS_PER_DAY=86400,
│   │   │   │                       #   DEFAULT_CARBON_INTENSITY_G_PER_KWH=250, EUR/kWh=0.28
│   │   │   ├── estimator.py        # estimate(findings, carbon_intensity) → EnergyEstimate (pure fn)
│   │   │   └── carbon.py           # async get_carbon_intensity(zone="DE") → float|None
│   │   ├── ai/
│   │   │   ├── base.py             # AIProvider ABC
│   │   │   ├── ollama_client.py    # OllamaProvider: POST /api/generate, stream=False
│   │   │   ├── claude_client.py    # stub for later (uses extended thinking)
│   │   │   └── prompts.py          # ANALYSIS_PROMPT_TEMPLATE with Step N: CoT structure
│   │   ├── models/
│   │   │   ├── analysis.py         # AnalyzeRequest, AnalyzeResponse, FindingResponse,
│   │   │   │                       #   AIOptimizationResult, OptimizationItem
│   │   │   ├── energy.py           # EnergyEstimate
│   │   │   └── dashboard.py        # DashboardSummary, HistoryPoint, LeaderboardEntry
│   │   ├── db/
│   │   │   └── database.py         # init_db(), save_analysis(); single `analyses` table
│   │   └── services/
│   │       ├── analysis_service.py # orchestrates: analyzers → energy → AI → DB
│   │       └── dashboard_service.py
│   ├── tests/
│   │   ├── fixtures/
│   │   │   ├── bad_code.cpp        # moved from root; no #includes (libclang parses without them)
│   │   │   ├── good_code.cpp
│   │   │   ├── bad_code.py
│   │   │   └── good_code.py
│   │   ├── test_cpp_analyzer.py
│   │   ├── test_python_analyzer.py
│   │   ├── test_energy_estimator.py
│   │   └── test_api_analyze.py
│   └── pyproject.toml
├── frontend/
│   └── src/
│       ├── api/client.ts
│       ├── components/
│       │   ├── CodeEditor.tsx       # Monaco editor
│       │   ├── FindingsList.tsx
│       │   ├── EnergyComparison.tsx # before/after kWh/€/CO₂
│       │   ├── ChainOfThought.tsx   # collapsible, splits on "Step N:" markers
│       │   └── SustainabilityScore.tsx
│       └── pages/
│           ├── Analyzer.tsx         # main page
│           ├── Dashboard.tsx        # Recharts LineChart + leaderboard
│           └── ROICalculator.tsx    # client-side only, no API call
├── docker/
│   ├── backend.Dockerfile
│   └── frontend.Dockerfile
├── docker-compose.yml               # backend:8000, frontend:3000; Ollama on host via host.docker.internal
└── .env.example
```

## Phases (check off as completed)
- [ ] **Phase 1** — Repo restructure + FastAPI skeleton (`/health` working, uv installs)
- [ ] **Phase 2** — Analyzers: promote `main.py` into `CppAnalyzer`, add `PythonAnalyzer`
- [ ] **Phase 3** — Energy estimator (pure function, constants grounded in real numbers)
- [ ] **Phase 4** — AI engine: `OllamaProvider` with in-prompt CoT, graceful degradation
- [ ] **Phase 5** — API routes + SQLite persistence
- [ ] **Phase 6** — React frontend (Monaco + findings + energy + CoT + dashboard)
- [ ] **Phase 7** — Docker Compose (backend + frontend; Ollama on host)
- [ ] **Phase 8** — Tests (≥60% branch coverage on analyzers/, energy/, api/routes/)
- [ ] **Phase 9** — README with ADRs + setup instructions

## Key Design Decisions

**`energy_weight` in `Finding`**: each detector declares its relative energy cost (e.g. `NESTED_LOOP=4.0`, `PASS_BY_VALUE=1.5`). The estimator is a pure function with no knowledge of pattern types — just sums weights.

**In-prompt chain-of-thought**: Ollama has no native extended thinking. Prompt uses `Step N:` markers (COMPLEXITY → ROOT CAUSE → REFACTORING OPTIONS → ENERGY IMPACT → RECOMMENDATION). Frontend splits on these markers. Claude client (when plugged in) uses native extended thinking instead.

**`AIProvider` ABC**: both `OllamaProvider` and `ClaudeProvider` implement `async get_optimizations(...) → AIOptimizationResult`. Switching = changing one setting in `config.py`.

**libclang temp file pattern**: libclang needs a real file path. Write source to `tempfile.NamedTemporaryFile`, parse, then delete. Same approach as the original `main.py`.

**SQLite, not Postgres**: no extra container; `aiosqlite` is async-compatible with FastAPI.

## Anti-Patterns Detected
| Pattern | Language | `energy_weight` | Detection method |
|---------|----------|-----------------|-----------------|
| `NESTED_LOOP` | C++, Python | 4.0 | libclang `FOR_STMT`/`WHILE_STMT` + `walk_preorder()`; Python `ast.For` depth tracking |
| `PASS_BY_VALUE` | C++ | 1.5 | libclang `PARM_DECL` where type is `vector`/`string`/`map`/`set`/`list` and `&` not in spelling |
| `BUSY_WAIT` | C++ | 3.0 | `while(true)` with no `wait`/`condition_variable` tokens |
| `POLLING` | Python | 3.0 | `while True:` body containing `sleep` or `time.time` |
| `NESTED_LIST_COMP` | Python | 2.0 | `ast.ListComp` with `len(generators) >= 2` |
| `WILDCARD_IMPORT` | Python | 0.5 | `from x import *` |

## API Surface
| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/analyze` | body: `{source_code, filename, language, run_ai, zone}` |
| `GET` | `/dashboard/summary` | aggregate stats |
| `GET` | `/dashboard/history?limit=50` | time series of scores |
| `GET` | `/dashboard/leaderboard` | top files by score |
| `GET` | `/health` | liveness |

## Energy Model
```
energy_joules_per_day = BASE_JOULES_PER_TICK × sum(finding.energy_weight) × EXECUTIONS_PER_DAY
kwh_per_year          = energy_joules_per_day × 365 × 2.778e-7
co2_kg_per_year       = kwh_per_year × carbon_intensity_g_per_kwh / 1000
cost_eur_per_year     = kwh_per_year × 0.28
optimized_*           = same formulas with energy_weight set to 30% of original (conservative 70% reduction)
```

## Running Locally
```bash
# Backend
cd backend && uv sync && uv run uvicorn app.main:app --reload

# Frontend
cd frontend && npm install && npm run dev

# Tests
cd backend && uv run pytest tests/ --cov=app --cov-report=term-missing

# Docker (requires .env with OLLAMA_BASE_URL)
docker compose up --build
```

## Existing Code to Reuse
- `main.py` (root) — `traverse()` and both check functions map directly to `CppAnalyzer._traverse()`, `_check_nested_loops()`, `_check_pass_by_value()`
- `bad_code.cpp` (root) — move to `backend/tests/fixtures/bad_code.cpp`; keep it include-free (intentional, libclang parses it without needing system headers)
