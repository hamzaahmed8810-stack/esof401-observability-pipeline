# ESOF401 Task Manager API — CI/CD & Observability Pipeline

A containerized FastAPI Task Manager application with an automated GitHub Actions pipeline and observability using Prometheus, Grafana, Loki, and Promtail.

- **Student:** Hamza Oglu (20232022007)
- **Course:** ESOF401
- **Repository:** https://github.com/hamzaahmed8810-stack/esof401-observability-pipeline

## Project Structure

```text
esof401-observability-pipeline/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── app/
│   ├── __init__.py
│   └── main.py
├── configs/
│   ├── dashboards/
│   │   └── esof401-dashboard.json
│   ├── grafana-dashboards.yml
│   ├── grafana-datasources.yml
│   ├── prometheus.yml
│   ├── loki-config.yml
│   └── promtail-config.yml
├── tests/
│   └── test_app.py
├── .env.example
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Architecture and Services

All five services run together using Docker Compose.

| Service | Purpose | URL |
|---|---|---|
| FastAPI | Task Manager API | http://localhost:8000 |
| Prometheus | Metrics collection | http://localhost:9090 |
| Grafana | Monitoring dashboards and log exploration | http://localhost:3000 |
| Loki | Centralized log storage | http://localhost:3100 |
| Promtail | Collects and sends logs to Loki | Internal network |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application and student information |
| GET | /health | Application health status |
| GET | /tasks | List tasks |
| POST | /tasks | Create a task |
| DELETE | /tasks/{task_id} | Delete a task |
| GET | /simulate-error | Simulate an HTTP 500 error |
| GET | /metrics | Expose Prometheus metrics |

## How to Run Locally

### 1. Prerequisites

- Docker Desktop with Docker Compose
- Git
- Python 3.12 (optional, for local automated tests)

### 2. Clone the Repository

```bash
git clone https://github.com/hamzaahmed8810-stack/esof401-observability-pipeline.git
cd esof401-observability-pipeline
```

### 3. Configure Environment Variables

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
notepad .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

Open the `.env` file and replace `CHANGE_ME` with your own password.

The `.env` file is excluded from Git and the Docker build context to avoid sharing private credentials.

### 4. Start All Services

```bash
docker compose up --build -d
```

Verify the containers:

```bash
docker compose ps
```

All five services should be running.

### 5. Run Automated Tests (Optional)

```bash
pip install -r requirements.txt
python -m pytest
```

### 6. Generate Sample Traffic

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/tasks
curl http://localhost:8000/simulate-error
curl -X DELETE http://localhost:8000/tasks/999999
```

On Windows, use `curl.exe` if needed.

The last two requests intentionally return HTTP 500 and HTTP 404 errors for monitoring and logging tests.

Repeat the requests and wait a few seconds for Prometheus to collect the metrics.

## Monitoring with Prometheus and Grafana

Open:

- Prometheus: http://localhost:9090/targets
- Grafana: http://localhost:3000

Confirm that the `esof401-task-api` target is UP in Prometheus.

Log in to Grafana using the username and password configured in `.env`.

Go to:

Dashboards > ESOF401 > ESOF401 Dashboard - Hamza Oglu (20232022007)

The dashboard and its data sources are automatically provisioned when Grafana starts. No manual dashboard setup is required.

The dashboard contains six panels:

1. API Status
2. Total HTTP Requests
3. Error Rate (4xx + 5xx)
4. Average Response Time
5. HTTP Requests by Endpoint and Status
6. HTTP Request Latency (p95)

### Dashboard Configuration

- `configs/grafana-datasources.yml`: automatically connects Grafana to Prometheus and Loki.
- `configs/grafana-dashboards.yml`: configures automatic dashboard provisioning.
- `configs/dashboards/esof401-dashboard.json`: contains the dashboard layout, panels, and queries.

## Centralized Logging with Loki

Open Grafana and go to Explore, then select Loki.

View all application logs:

```logql
{job="esof401-app"} | json
```

Filter error logs:

```logql
{job="esof401-app"} | json | level="ERROR"
```

Filter warning logs:

```logql
{job="esof401-app"} | json | level="WARNING"
```

Example structured JSON log:

```json
{
  "timestamp": "2026-12-20T21:19:30.159870+00:00",
  "level": "ERROR",
  "service": "esof401-task-api",
  "student": "Hamza Oglu (20232022007)",
  "message": "Simulated critical failure triggered on /simulate-error"
}
```

## CI/CD Pipeline

The GitHub Actions workflow is located in `.github/workflows/ci-cd.yml`.

It runs automatically on push and pull request events.

Pipeline steps:

1. Check out the repository.
2. Set up Python 3.12.
3. Install dependencies.
4. Run four automated pytest tests.
5. Build the Docker image.
6. Verify the built image.

## Stop the Application

```bash
docker compose down
```

This project demonstrates application packaging, automated testing,
container image building, monitoring, and centralized logging.