from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.router import api_router
from app.rabbitmq.connection import rabbitmq_manager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await rabbitmq_manager.connect()
    app.state.rabbitmq_connection = rabbitmq_manager.connection
    yield
    # Shutdown
    await rabbitmq_manager.close()

app = FastAPI(title="Notification Service API", lifespan=lifespan)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Notification Service API"}
