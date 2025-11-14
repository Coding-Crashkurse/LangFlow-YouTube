# Langflow Study Stack

A minimal Langflow application for study-related experiments. It restores the
Basic Prompting flow, ships with two custom study components, and exposes a
PostgreSQL-backed Langflow runtime through Docker or Podman.

## Directory layout

```
.
+-- components/               # Custom categories discoverable by Langflow
¦   +-- research_helpers/
¦   +-- study_tools/
+-- flows/                    # JSON exports bundled into the image
¦   +-- basic_prompting.json
+-- langflow-config-dir/      # Placeholder for Langflow DB/logs inside container
+-- docker.env                # Runtime env vars copied into /app/.env
+-- docker-compose.yml        # Langflow + PostgreSQL stack (no volumes)
+-- Dockerfile                # Builds a deployable Langflow image
+-- pyproject.toml / uv.lock  # Optional custom dependencies
+-- README.md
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
  `uv run langflow run --env-file .env`).
- `docker.env` is copied into the image as `/app/.env` and also mounted via
  `docker-compose`. Update `OPENAI_API_KEY` there before building.
- Important variables already set:
  - `LANGFLOW_AUTO_LOGIN=True` ensures flows and components load on startup.
  - `LANGFLOW_LOAD_FLOWS_PATH=/app/flows` and `LANGFLOW_COMPONENTS_PATH=/app/components`
    register the packaged assets.
  - `LANGFLOW_DATABASE_URL=postgresql+psycopg://langflow:langflow@postgres:5432/langflow`
    boots Langflow against PostgreSQL instead of the default SQLite database.
  - `LANGFLOW_LOG_ENV=container` enables JSON logs in container mode.

## Build and run with Docker or Podman

The stack is intentionally volume-free so the PostgreSQL database lives only for
the lifetime of the containers.

1. Export your API key: `setx OPENAI_API_KEY <your-key>` (Windows) or add it to
   `docker.env`.
2. Build the Langflow image: `docker compose build` (or `podman compose build`).
3. Start everything: `docker compose up`.
4. Visit `http://localhost:7860` to log into Langflow (auto-login is enabled).

To stop the stack press `Ctrl+C`, then run `docker compose down` to clear the
ephemeral PostgreSQL database. Replace `docker` with `podman` if you prefer the
Podman runtime—the configuration stays the same.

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

A successful response confirms that the packaged flow, custom components, and
PostgreSQL-backed Langflow runtime all work together.

## Developing further

- Add extra flows under `flows/` and rebuild—everything in that folder is loaded
  automatically.
- Place new component folders under `components/<category>/` (remember the
  required `__init__.py`).
- If you introduce additional Python dependencies, declare them in
  `pyproject.toml`, regenerate `uv.lock`, and then re-add a build step such as
  `COPY pyproject.toml uv.lock /app/` plus `RUN uv pip install --system --no-cache .`
  inside the Dockerfile.
- Replace PostgreSQL credentials or attach a managed database by editing
  `docker.env` and the `LANGFLOW_DATABASE_URL` accordingly.
