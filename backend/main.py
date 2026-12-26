from fastapi import FastAPI
from backend.routes.faturas import router
from contextlib import asynccontextmanager
from backend.scheduler import scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)

app.include_router(router)