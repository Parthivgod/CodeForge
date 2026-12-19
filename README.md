# CodeForge

CodeForge is a research prototype for exploring how a monolithic codebase might be split into services. It parses source files into a code graph, groups related code, and presents candidate boundaries and risk annotations in an interactive React dashboard.

## Run locally

Use Python 3.10, Node.js 20.19 or newer, and Git. In one terminal, start the FastAPI API from the repository root:

```sh
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Start the dashboard in a second terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. Submit a small source archive or a Git repository URL you trust. API documentation is available at [localhost:8000/docs](http://localhost:8000/docs).

The local API accepts source archives and repository URLs. Keep it on a trusted machine.

## Analysis workflow

1. Tree-sitter parses source files and the backend builds a graph of code entities.
2. Optional AWS Bedrock analysis classifies nodes, adds relationships, and annotates risks.
3. Graph features and clustering propose candidate groups. The dashboard lets you inspect nodes and related code.

To enable Bedrock, start the backend with `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, and the Bedrock model IDs in `MODEL_MAPPER`, `MODEL_LINKER`, and `MODEL_SENTINEL`. With AWS credentials absent, the orchestrator skips that stage. Bedrock can receive portions of submitted source and incur usage costs.

Review proposed boundaries against the application’s runtime dependencies, data ownership, and deployment requirements. The prototype provides candidates for that review.

See [system architecture](ARCHITECTURE.md) and [Bedrock cost estimates](COST_ANALYSIS.md).
