from fastapi import FastAPI
from backend.routes.faturas import router
from backend.routes.notificacoes import router as r
from contextlib import asynccontextmanager
from backend.scheduler import scheduler
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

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
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(router)
app.include_router(r)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")