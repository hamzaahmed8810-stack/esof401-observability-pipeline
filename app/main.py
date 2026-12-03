import os
import json
import logging
import time
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Structured JSON logging setup
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "esof401-task-api",
            "student": "Hamza Ozkan (20232022007)",
            "message": record.getMessage(),
        }
        return json.dumps(log_data)

os.makedirs("logs", exist_ok=True)
logger = logging.getLogger("esof401_app")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
file_handler = logging.FileHandler("logs/app.log")
file_handler.setFormatter(JsonFormatter())
logger.handlers = [handler, file_handler]

# Prometheus metrics
REQUEST_COUNT = Counter(
    "app_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "app_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"]
)

app = FastAPI(title="ESOF401 Task Manager API", version="1.0.0")

# Middleware to record request count and latency
@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=str(response.status_code)
    ).inc()
    REQUEST_LATENCY.labels(endpoint=request.url.path).observe(duration)
    return response

# In-memory task storage
tasks_db = [
    {"id": 1, "title": "Finish ESOF401 Docker Setup", "done": False},
    {"id": 2, "title": "Configure Prometheus and Grafana", "done": False}
]

class TaskCreate(BaseModel):
    title: str
    done: bool = False

# API endpoints
@app.get("/")
def home():
    logger.info("Home endpoint accessed")
    return {
        "app": "ESOF401 Task Manager API",
        "owner": "Hamza Ozkan",
        "student_id": "20232022007",
        "status": "running"
    }

@app.get("/health")
def health_check():
    logger.info("Health check passed")
    return {"status": "healthy", "service": "esof401-task-api"}

@app.get("/tasks")
def get_tasks():
    logger.info(f"Retrieved {len(tasks_db)} tasks")
    return {"tasks": tasks_db}

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    new_id = max([t["id"] for t in tasks_db], default=0) + 1
    new_task = {"id": new_id, "title": task.title, "done": task.done}
    tasks_db.append(new_task)
    logger.info(f"Created new task with id={new_id}: {task.title}")
    return new_task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for index, task in enumerate(tasks_db):
        if task["id"] == task_id:
            deleted = tasks_db.pop(index)
            logger.info(f"Deleted task id={task_id}")
            return {"deleted": deleted}
    logger.warning(f"Attempted to delete non-existent task id={task_id}")
    raise HTTPException(status_code=404, detail="Task not found")

@app.get("/simulate-error")
def simulate_error():
    logger.error("Simulated critical failure triggered on /simulate-error")
    return JSONResponse(
        status_code=500,
        content={"error": "Simulated internal server error for observability testing"}
    )

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)