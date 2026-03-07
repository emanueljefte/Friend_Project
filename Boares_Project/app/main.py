from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.api import api_router
from app.db.session import init_db
from app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Iniciando aplicação e base de dados...")
    init_db() 
    
    yield
    
    print("Encerrando aplicação...")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        lifespan=lifespan
    )

    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,            
        allow_credentials=True,
        allow_methods=["*"],              
        allow_headers=["*"],              
    )

    app.include_router(api_router, prefix=settings.API_V1_STR)

    return app

app = create_app()