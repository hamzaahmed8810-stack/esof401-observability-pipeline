# ESOF401 Task Manager API — CI/CD & Observability Pipeline

A containerized FastAPI Task Manager microservice with an automated GitHub Actions CI/CD pipeline and a full-stack observability setup using Prometheus, Grafana, Loki, and Promtail.

- **Student:** Hamza Oglu (`20232022007`)
- **Course:** ESOF401
- **Repository:** https://github.com/hamzaahmed8810-stack/esof401-observability-pipeline

## Project Structure

```text
esof401-observability-pipeline/
├── .github/
│   └── workflows/
│       └── ci-cd.yml            # GitHub Actions pipeline (build, test, Docker image verification)
├── app/
│   └── main.py                  # FastAPI app, Prometheus metrics, and structured JSON logging
├── configs/
│   ├── grafana-datasources.yml  # Grafana auto-provisioning for Prometheus and Loki
│   ├── loki-config.yml          # Loki server and TSDB storage configuration
│   ├── prometheus.yml           # Prometheus scrape configuration
│   └── promtail-config.yml      # Promtail log collection and Loki push configuration
├── tests/
│   └── test_app.py              # Automated pytest tests
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Architecture & Services

All five services are orchestrated with Docker Compose:

| Container | Role | Host URL / Port |
| :--- | :--- | :--- |
| `esof401-app` | FastAPI Task Manager API (`esof401-task-api`) | `http://localhost:8000` |
| `esof401-prometheus` | Metrics collection & target scraping | `http://localhost:9090` |
| `esof401-grafana` | Dashboards & log exploration UI | `http://localhost:3000` |
| `esof401-loki` | Log aggregation & storage | `http://localhost:3100` |
| `esof401-promtail` | Log shipper sending JSON logs to Loki | Internal network |

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Returns application metadata (`app`, `owner`, `student_id`, `status`) |
| `GET` | `/health` | Health check returning `healthy` and service name (`esof401-task-api`) |
| `GET` | `/tasks` | Lists tasks (`200 OK`) |
| `POST` | `/tasks` | Creates a new task (`201 Created`) |
| `DELETE` | `/tasks/{task_id}` | Deletes a task by ID (`404 Not Found` if missing) |
| `GET` | `/simulate-error` | Simulates an internal error (`500`) and emits a structured `ERROR` JSON log |
| `GET` | `/metrics` | Exposes Prometheus metrics (`app_requests_total`, `app_request_duration_seconds`) |

## How to Run Locally

### Prerequisites
- Docker Desktop (with Docker Compose)
- Git
- Python 3.12 (optional, only if running tests outside Docker)

### 1. Clone and Start the Stack
```bash
git clone [https://github.com/hamzaahmed8810-stack/esof401-observability-pipeline.git](https://github.com/hamzaahmed8810-stack/esof401-observability-pipeline.git)
cd esof401-observability-pipeline
docker compose up --build -d
```

Verify that all five containers are running:
```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

### 2. Run Automated Tests Locally (Optional)
```bash
pip install -r requirements.txt
python -m pytest
```

### 3. Verify Endpoints & Generate Sample Traffic
```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/tasks
curl http://localhost:8000/simulate-error
```

## Observability Verification

- **Prometheus Targets:** Open `http://localhost:9090/targets` and confirm `esof401-task-api` (`http://app:8000/metrics`) is in state **`UP`**.
- **Grafana Dashboard:** Open `http://localhost:3000`. Both `Prometheus` and `Loki` data sources are auto-provisioned via `configs/grafana-datasources.yml`. The **`ESOF401 Dashboard - Hamza Oglu (20232022007)`** includes six panels (created in the Grafana UI):
  - **API Status**
  - **Total HTTP Requests** & **HTTP Requests by Endpoint & Status** (`app_requests_total`)
  - **Error Rate (4xx + 5xx):**
    ```promql
    100 * (sum(app_requests_total{status=~"[45].."}) or vector(0)) / sum(app_requests_total)
    ```
  - **Average Response Time:**
    ```promql
    sum(app_request_duration_seconds_sum) / sum(app_request_duration_seconds_count)
    ```
  - **HTTP Request Latency (p95):**
    ```promql
    histogram_quantile(0.95, sum by (le) (rate(app_request_duration_seconds_bucket[5m])))
    ```
- **Loki Logs:** Open **Explore → Loki** in Grafana and run:
  - All structured logs (`INFO`, `WARNING`, `ERROR`):
    ```logql
    {job="esof401-app"} | json
    ```
  - Filter by error level only:
    ```logql
    {job="esof401-app"} | json | level="ERROR"
    ```

### Structured JSON Log Format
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

The workflow in `.github/workflows/ci-cd.yml` runs on every `push` and `pull_request` via the **`build-test-package`** job:
1. Check out repository code
2. Set up Python 3.12
3. Install dependencies
4. Run automated tests (`pytest`)
5. Build the Docker image
6. Verify the built Docker image
