from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine
from .preparar import preparar_banco
from .routers import agenda, assistente, atividades, categorias, frentes, materiais, objetivos, oportunidades

load_dotenv()

preparar_banco(engine)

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
app.include_router(objetivos.router)
app.include_router(materiais.router)
app.include_router(categorias.router)
app.include_router(agenda.router)
app.include_router(assistente.router)
