from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import agenda, atividades, frentes, oportunidades

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="LUME", description="Organize suas frentes, atividades e oportunidades.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(frentes.router)
app.include_router(atividades.router)
app.include_router(oportunidades.router)
app.include_router(agenda.router)
