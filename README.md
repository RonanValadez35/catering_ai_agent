# Catering AI Agent

A portfolio project for Tideglass House, a fictional wedding and social event venue.
The [business data](BUSINESS_REQUIREMENTS.md) and configuration are ready. The
current command checks settings locally. The [terminal agent](PROJECT_PLAN.md#stage-2)
is the next step.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if needed.
On macOS with Homebrew, run `brew install uv`. From the repository root, run

```sh
uv python install
uv sync --locked
uv run --locked --no-env-file catering-ai-agent
```

The project pins Python 3.12.12 in `.python-version`. uv manages the local
`.venv` automatically. A first install may download packages. No API account,
database or credentials are needed for offline checks.

With the default settings, the command prints
`Configuration valid (offline, timeout 30s).`

## Configure local settings

If you want local overrides, copy the template once without overwriting an existing file.

```sh
cp -n .env.example .env
uv run --locked --env-file .env catering-ai-agent
```

Keep real credentials in the ignored `.env` file. Only put placeholders in
`.env.example`. The [configuration loader](src/catering_ai_agent/config.py)
reads the process environment when you call `load_settings(mode)`.
Use `--env-file .env` to have uv load the file before starting Python.

| Variable | Default | Meaning |
|---|---|---|
| `OPENAI_API_KEY` | Empty | Required only for live mode |
| `OPENAI_MODEL` | Empty | Chat model ID for Stage 2 |
| `REQUEST_TIMEOUT` | 30 | Whole seconds from 1 through 120 |
| `LANGSMITH_TRACING` | false | Tracing preference for the future agent |
| `LANGSMITH_API_KEY` | Empty | Optional tracing credential |
| `DATABASE_URL` | Empty | Optional database connection string |

To check live settings, run `uv run --locked --env-file .env catering-ai-agent --mode live`.
This checks for a nonblank provider key without contacting the provider or
verifying that the key works. No command at this stage makes model calls.

## Test and maintain the lockfile

```sh
uv lock --check
uv sync --locked
uv run --offline --no-sync --no-env-file pytest -v
```

The [tests](tests/test_config.py) use temporary environment values and fake
credentials. The [GitHub Actions workflow](.github/workflows/ci.yml) installs
the pinned interpreter, syncs locked dependencies and runs these tests on
pushes and pull requests. The test command runs after the sync so uv needs
no network access during testing.

When changing dependencies, use `uv add` or `uv add --dev`. If you edit
requirements manually, run `uv lock` and review the changes. Keep
`pyproject.toml` and `uv.lock` together in Git. Locked sync fails when
the lockfile needs an update.
