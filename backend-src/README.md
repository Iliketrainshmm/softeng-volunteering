Source for backend

[uv](https://docs.astral.sh/uv/) is the preferred package manager for this project however is not necessary. Equivalent commands will be shown with pip for completeness but I would strongly recommend uv.

This project targets [python 3.14](https://www.python.org/downloads/release/python-3140/)

```bash
uv python pin 3.14
```

# Dependencies
## uv
```bash
uv sync --all-extras
source .venv/bin/activate
```

## pip
```bash
python3.14 -m venv .venv
source .venv/bin/activate 2>/dev/null   # Linux/macOS
.venv\Scripts\activate 2>/dev/null      # Windows
pip install -e . && pip install --group dev
```

# Lock File / Dependency Export

Server dockerfile installs the pinned dependencies in [requirements.txt](requirements.txt). If changing dependencies, remember to repin your dependencies or the new package will **not** be deployed.

## uv
```bash
uv lock                                                   
uv export --frozen --no-hashes --no-dev -o requirements.txt  
```

## pip
```bash
pip freeze > requirements.txt
```

As this source is nested, you may want to create a symlink for .venv to the root of the project for IDE typechecking:

```bash
# run from git root
ln -s backend-src/.venv .venv 2>/dev/null # Linux/macOS
New-Item -ItemType SymbolicLink -Path .venv -Target backend-src\.venv 2>/dev/null      # Windows as admin
```

# Local Development
It is technically not required to use docker as you can create a .env file/ export the jwt_auth key + database url env variables, but it is highly reccomended to use docker
## Docker
Start the Docker daemon:
```bash
sudo systemctl start docker 2>/dev/null # Linux
open -a Docker 2>/dev/null # MacOS
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe" 2>/dev/null # Windows (may vary on path)
```

### Starting the stack
```bash
docker compose up
```
This starts the PostgreSQL database and FastAPI backend. The API is available at `http://localhost:10000` (docs at `/docs`).

### Rebuilding after schema or Dockerfile changes
PostgreSQL only runs init scripts (`sql/schema.sql`) on a **fresh** database volume. Changing the schema or Dockerfiles requires a rebuild of the images and recreation of the volume:
```bash
docker compose down -v        # stop containers and delete the data volume
docker compose build           # rebuild images with the latest source
docker compose up              # start fresh
```
Omitting `build` will reuse the old image with the stale schema baked in. Omitting `-v` will keep the old data volume and PostgreSQL will skip the init script.

### Tests
Tests also use Docker containers so no separate database setup is needed.

## Formatting

```bash
ruff format
```

## Linting 

```bash
ruff check --fix
```

## Static Analysis

```bash
pyrefly check
```

# Testing
```
pytest
```
(default -n auto arg for multiprocess parallelism)
NOTE: tests require docker daemon to run

# CI/CD
Checks

- Formatting (`ruff check`)
- Typing (`pyrefly check`)

# Project Structure
- src
  - api (api endpoints)
  - db (core database)
  - [config.py](src/config.py) (server config)
  - [main.py](src/main.py)
- tests (integration + unit tests)
- sql (sql schema file)
- [init_db.py](init_db.py) (helper script to apply schema file to db)
- [main.tf](main.tf) (terraform for deployment)

# Deployment 
FastAPI server with PostgreSQL database.
Server is hosted on render
Database is hosted on neon

These are managed by @williamorriss via the j0johnlet-web dummy account

These are free tier accounts so their api keys are not particularly sensitive, however, it is always best practice to use github secrets/ .env rather than committing API keys.

# Contributing

Try to update the readme with each feature to keep it in sync.