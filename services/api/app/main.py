from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST, Gauge
from starlette.responses import Response
import time
from typing import Optional

from .database import engine, Base, Item, get_db

# Создаем таблицы в БД (в проде используют миграции, но для демо сойдет)
Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- Метрики Prometheus ---
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency', ['method', 'endpoint'])
DB_QUERY_COUNT = Counter('db_queries_total', 'Total DB queries')
ACTIVE_REQUESTS = Gauge('active_requests', 'Active requests')

@app.middleware("http")
async def monitor_requests(request, call_next):
    method = request.method
    path = request.url.path

    REQUEST_COUNT.labels(method=method, endpoint=path).inc()

    current = ACTIVE_REQUESTS._value.get()  # Получаем текущее значение
    ACTIVE_REQUESTS.set(current + 1)  # Увеличиваем через set

    start_time = time.time()
    response = await call_next(request)
    latency = time.time() - start_time

    REQUEST_LATENCY.labels(method=method, endpoint=path).observe(latency)

    current = ACTIVE_REQUESTS._value.get()
    ACTIVE_REQUESTS.set(current - 1)  # Уменьшаем через set

    return response

# Эндпоинт для метрик (нужен Prometheus, чтобы их забрать)
@app.get("/metrics")
def get_metrics():
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)

# --- Бизнес-логика ---
@app.get("/")
def read_root():
    return {"message": "Hello, SRE World!"}

@app.post("/items/")
def create_item(name: str, description: Optional[str] = None, db: Session = Depends(get_db)):
    DB_QUERY_COUNT.inc() # Считаем запрос к БД
    item = Item(name=name, description=description)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get("/items/{item_id}")
def read_item(item_id: int, db: Session = Depends(get_db)):
    DB_QUERY_COUNT.inc() # Считаем запрос к БД
    item = db.query(Item).filter(Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item