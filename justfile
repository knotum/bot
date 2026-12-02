set shell := ["bash", "-cu"]

# --- Quality ---

lint:
    uv run ruff check

format-check:
    uv run ruff format --check

typecheck:
    uv run ty check

static-checks: lint format-check typecheck

# Everything that must be green before a push; CI's `check` job runs the same.
check: static-checks test

# --- Bot ---

# The local knotum-core checkout; its folder still has its old name.
core_path := "../skillcore"

dev:
    @echo "Starting knotum Bot..."
    @uv run -m knotum_bot

# Also sync the slash commands on start.
dev-synced:
    @DISCORD__SYNC_COMMANDS=true just dev

# Run against the local knotum-core checkout instead of the pinned release.
dev-local-core:
    @echo "Starting knotum Bot with editable knotum-core..."
    @uv run --with-editable {{ core_path }} -m knotum_bot

# --- Testing ---

test:
    uv run pytest

test-v:
    uv run pytest -v

test-file file:
    uv run pytest {{ file }}

test-one test:
    uv run pytest -k {{ test }}

# --- Docker ---

# knotum-core is private, so the build needs a read token as a build secret.
docker-build image="knotum-bot:local":
    @test -n "${KNOTUM_READ_TOKEN:-}" || (echo 'Set KNOTUM_READ_TOKEN, for example: export KNOTUM_READ_TOKEN=$(gh auth token)' >&2; exit 1)
    docker build --secret id=github_token,env=KNOTUM_READ_TOKEN -t {{ image }} .

docker-run image="knotum-bot:local":
    docker run --rm --env-file .env {{ image }}
