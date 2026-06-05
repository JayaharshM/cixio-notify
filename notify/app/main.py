from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.router import api_router
from app.rabbitmq.connection import rabbitmq_manager
from app.db.connection import db_manager
import asyncio
from app.scheduler.worker import start_scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await rabbitmq_manager.connect()
    app.state.rabbitmq_connection = rabbitmq_manager.connection

    await db_manager.connect()
    app.state.db_pool = db_manager.pool

    await db_manager.init_db()
    
    scheduler_task = asyncio.create_task(
        start_scheduler(db_manager.pool, rabbitmq_manager.connection)
    )
    
    # Run the n8n sync script in the background so it doesn't block server startup
    import subprocess
    subprocess.Popen(["python", "scripts/sync_n8n.py"])
    
    yield
    # Shutdown
    scheduler_task.cancel()
    try:
        await scheduler_task
    except asyncio.CancelledError:
        pass
        
    await rabbitmq_manager.close()
    await db_manager.close()

app = FastAPI(title="Notification Service API", lifespan=lifespan)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Notification Service API"}
