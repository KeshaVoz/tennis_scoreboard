# Tenis scoreboard

A high-performance tennis scoreboard system with automated CI/CD pipeline.

*   **Project + review BEFORE refactoring:**
    ```bash
    git checkout 34c5e30
    ```
*   **Project + review AFTER refactoring:**
    ```bash
    git checkout 3d8c315
    ```

## Quick Start (Local Development)

### 1. Configure environment variables

Copy the example environment file and update the values with your own credentials:

```bash
cp .env.example .env
```

### 2. Start services

Run the local development stack:

```bash
docker compose -f docker-compose.local.yaml up -d
```

### 3. Open the app

- **Web UI**: http://localhost:8000
- **API Documentation (Swagger)**: http://localhost:8000/docs

### 4. Running Tests Local

To run the automated test suite inside the Docker containers, use the following commands:

```bash
# Tests
docker compose -f docker-compose.local.yaml exec app python -m pytest app/tests/ -v -s

```

**Stack**: FastAPI · PostgreSQL · Pytest · GitHub Actions · Docker
