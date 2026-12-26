from fastapi import FastAPI
from backend.routes.faturas import router
from contextlib import asynccontextmanager
from backend.scheduler import scheduler
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_credentials=False,
    allow_methods=["GET", "PATCH"],
    allow_headers=["Content-Type"],
)

app.include_router(router)