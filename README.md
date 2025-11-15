# Langflow Study Stack

A minimal Langflow application for study-related experiments. It restores the
Basic Prompting flow, ships with two custom study components, and exposes a
PostgreSQL-backed Langflow runtime through Docker or Podman.

## Directory layout

```
.
|- components/               # Custom categories discoverable by Langflow
|  |- research_helpers/
|  |- study_tools/
|- flows/                    # JSON exports bundled into the image
|  |- basic_prompting.json
|- langflow-config-dir/      # Placeholder for Langflow DB/logs inside container
|- .env.example              # Template for local secrets (.env is gitignored)
|- docker.env.example        # Template for container secrets (docker.env is gitignored)
|- docker-compose.yml        # Langflow + PostgreSQL stack (no volumes)
|- Dockerfile                # Builds a deployable Langflow image
|- pyproject.toml / uv.lock  # Optional custom dependencies
`- README.md
```

## Custom components

| Component | Location | Purpose |
|-----------|----------|---------|
| `StudyNoteComposer` | `components/study_tools` | Turns a short idea into a structured study brief that you can feed into LLMs as a system prompt. |
| `ReferenceContextualizer` | `components/research_helpers` | Normalizes free-form references and emits both structured data and a cite-ready message. |

Both inherit from `langflow.custom.Component`, expose typed inputs/outputs, and are
automatically loaded because `LANGFLOW_COMPONENTS_PATH=/app/components`.

## Bundled flow

`flows/basic_prompting.json` is a cleaned export of the Basic Prompting starter
flow. Its Langflow flow ID is `a530f974-2d36-456c-86d4-d1f4ba3b33a7`, which you
can target directly through the Langflow REST API.

## Environment configuration

- `.env` keeps workstation-only secrets (for example the OpenAI key when running
  `uv run langflow run --env-file .env`). Use `.env.example` as the template, and
  remember the actual `.env` file is gitignored.
- `docker.env` is copied into the image as `/app/.env` and also mounted via
  `docker-compose`. Use `docker.env.example` as the starting point and update
  `OPENAI_API_KEY` plus the Langfuse secrets before building—`docker.env` is also
  gitignored by default.
- Important variables already set:
  - `LANGFLOW_AUTO_LOGIN=True` ensures flows and components load on startup.
  - `LANGFLOW_LOAD_FLOWS_PATH=/app/flows` and `LANGFLOW_COMPONENTS_PATH=/app/components`
    register the packaged assets.
  - `LANGFLOW_DATABASE_URL=postgresql+psycopg://langflow:langflow@postgres:5432/langflow`
    boots Langflow against PostgreSQL instead of the default SQLite database.
  - `LANGFLOW_LOG_ENV=container` enables JSON logs in container mode.
  - `LANGFUSE_SECRET_KEY`, `LANGFUSE_PUBLIC_KEY`, and `LANGFUSE_HOST` (defaults to
    `http://langfuse:3000`) wire Langflow v2 tracing into whichever Langfuse
    deployment you choose.
- Langfuse server variables (only required if you run the bundled Langfuse container):
  - `LANGFUSE_DATABASE_URL` points the Langfuse API/UI to its own Postgres service.
  - `LANGFUSE_NEXTAUTH_URL`, `LANGFUSE_NEXTAUTH_SECRET`, `LANGFUSE_SALT`, and
    `LANGFUSE_ENCRYPTION_KEY` satisfy Langfuse’s mandatory auth and crypto settings.
  - `LANGFUSE_DB_USER`, `LANGFUSE_DB_PASSWORD`, and `LANGFUSE_DB_NAME` seed the Langfuse Postgres container.

## Enable Langfuse tracing

1. Generate Langfuse API keys (secret and public) plus your Langfuse host URL.
2. Set the values in `.env` for local runs or `docker.env` for container runs.
3. Decide which Langfuse endpoint to target:
   - Self-hosted (default): leave `LANGFUSE_HOST=http://langfuse:3000` so Langflow
     reaches the bundled Langfuse container over the Docker network.
   - Langfuse Cloud or remote: change `LANGFUSE_HOST` to your cloud URL.
4. Start Langflow (`uv run langflow run --env-file .env` locally or `docker compose up`).
5. Exercise any flow; Langflow v2 now streams trace data to Langfuse.

To verify the container can reach Langfuse, run:

```bash
docker compose exec langflow \
  python -c "import requests, os; addr = os.environ['LANGFUSE_HOST']; print(addr); print(requests.get(addr, timeout=5).status_code)"
```

A `200` status code confirms connectivity. Remove or clear the variables to disable
tracing.

## Self-hosted Langfuse service (v2)

The compose stack now includes a Langfuse v2 API/UI container (`langfuse`) and its
own Postgres service (`langfuse-db`). To bring it online:

1. Fill in the required secrets inside `docker.env` (or `.env`):
   - `LANGFUSE_NEXTAUTH_SECRET=$(openssl rand -base64 32)`
   - `LANGFUSE_SALT=$(openssl rand -base64 32)`
   - `LANGFUSE_ENCRYPTION_KEY=$(openssl rand -hex 32)`
   - Adjust `LANGFUSE_DATABASE_URL`, `LANGFUSE_DB_*`, or `LANGFUSE_NEXTAUTH_URL`
     if you run Langfuse behind a proxy or external database.
2. Launch the containers: `docker compose up langfuse-db langfuse` (or simply include
   them in your normal `docker compose up`).
3. Visit `http://localhost:3000` and create the first Langfuse account, organization,
   and project through the UI. Optional: preset these resources with
   `LANGFUSE_INIT_*` variables described in the Langfuse docs.
4. Generate a Langfuse project API key pair in the UI and copy them back into
   `LANGFUSE_PUBLIC_KEY`/`LANGFUSE_SECRET_KEY` so Langflow can stream traces.
5. Use the built-in health endpoints to monitor availability:

```bash
curl http://localhost:3000/api/public/health
curl http://localhost:3000/api/public/ready
```

Both should return `200 OK` once Langfuse is accepting traffic. The Postgres container
remains ephemeral (no volumes) to match the rest of this example stack.

## Build and run with Docker or Podman

The stack is intentionally volume-free so the PostgreSQL database exists only for
the lifetime of the containers.

1. Export your API key: `setx OPENAI_API_KEY <your-key>` (Windows) or add it to
   `docker.env`.
2. Build the Langflow image: `docker compose build` (or `podman compose build`).
3. Start everything: `docker compose up`.
4. Visit `http://localhost:7860` to log into Langflow (auto-login is enabled).

To stop the stack press `Ctrl+C`, then run `docker compose down` to clear the
PostgreSQL data. Replace `docker` with `podman` if you prefer the Podman runtime.

## Call the Basic Prompting flow programmatically

After `docker compose up`, trigger the flow through the Langflow API:

```bash
curl --request POST \
  --url "http://localhost:7860/api/v1/run/a530f974-2d36-456c-86d4-d1f4ba3b33a7?stream=true" \
  --header 'Content-Type: application/json' \
  --data '{
    "input_value": "Fasse die Grundlagen von Retrieval-Augmented Generation zusammen.",
    "output_type": "chat",
    "input_type": "chat",
    "session_id": "basic_prompting_demo"
  }'
```

A successful response confirms that the packaged flow, custom components, and the
PostgreSQL-backed Langflow runtime all work together.

## Developing further

- Add extra flows under `flows/` and rebuild; everything in that folder is loaded
  automatically.
- Place new component folders under `components/<category>/` (remember the
  required `__init__.py`).
- If you introduce additional Python dependencies, declare them in
  `pyproject.toml`, regenerate `uv.lock`, then copy both files into the image and
  add `RUN uv pip install --system --no-cache .` back into the Dockerfile.
- Replace PostgreSQL credentials or attach a managed database by editing
  `docker.env` and the `LANGFLOW_DATABASE_URL` accordingly.
